"""
Score every note in a library domain for curation: use, question served, tension, source and name.

    python -I note_value.py <home> <Domain>
    python -I note_value.py <home> <Domain> --csv <file>

It reads only; --csv writes the table to the file given. A note is a Markdown file under Knowledge/
whose frontmatter has `local_copy:`. For each note of the domain it reports:

  links      how many concept pages, synthesis pages, notes and pieces of Work/ link it (resolved
             paths); Studies/ and Lessons/, the older folders, count too where they are present
  pages      how many of those are concept or synthesis pages, the ones that carry its claims on
  questions  the numbered questions its "Why it is here" names, and whether each still exists
  tension    whether a [!WARNING] callout sits on it or names it from elsewhere
  source     whether its local_copy is on disk, and whether the file name says what it is
  shared     other notes on the same local_copy (a book's chapters share one, by design)

and a proposed verdict, never applied: keep, review or candidate. A note in a tension is never a
candidate. The verdict is a starting point for the owner's table, not a decision. Where the home has
no RESEARCHER.md, or no numbered questions in it, no question is taken as dead.

Exit codes: 0 reported · 1 the home is not a folder · 2 the command line cannot be read.
"""
import argparse
import collections
import csv
import dataclasses
import pathlib
import re
import sys

__all__ = []

EXPLICIT_NAME = re.compile(
    r"^[A-Z][A-Za-z\u00C0-\u017F'&.-]*(?:_[A-Za-z][A-Za-z\u00C0-\u017F'&.-]*)*_(?:\d{4}|ND)_[A-Za-z0-9]"
)
FRONTMATTER = re.compile(
    r'\A---\n(.*?)\n---\n',
    re.DOTALL,
)
LINK = re.compile(r'\]\(([^)#\s]+\.md)(?:#[^)]*)?\)')
NUMBERED_QUESTION = re.compile(
    r'^(?:- \*\*)?(\d+)\.(?:\*\*)?\s',
    re.MULTILINE,
)
# `Question 3` in the languages a note is most often written in; the label belongs in English.
QUESTION_MENTION = re.compile(''.join([
    r'(?:[Qq]uestions?|[Pp]reguntas?|[Pp]erguntas?|[Qq]uest(?:ão|ões)|[Ff]ragen?|[Dd]omand[ae])',
    r'\s+((?:\d+(?:\s*(?:,|and|und|et|e|y|&)\s*)?)+)',
]))
WARNING_BLOCK = re.compile(r'> \[!WARNING\].*?(?:\n>.*)*')
# Where the owner's own work may link a note: the folder of today, then the older ones.
WORK_FOLDERS = (
    'Work',
    'Lessons',
    'Studies',
)


@dataclasses.dataclass(frozen=True)
class LinkIndex:
    """
    Who links each file, which of those are pages, and which files a warning touches.
    """
    incoming: dict[pathlib.Path, set[pathlib.Path]]
    pages: dict[pathlib.Path, set[pathlib.Path]]
    warned: set[pathlib.Path]


def frontmatter(
    text: str,
) -> dict[str, str]:
    """
    The top-level `key: value` lines of a file's frontmatter.
    """
    found = FRONTMATTER.match(text)
    lines = found.group(1).splitlines() if found else []
    pairs = [
        line.split(':', 1)
        for line
        in lines
        if ':' in line
        and not line.startswith((' ', '-'))
    ]
    fields = {
        key.strip(): _unquoted(value)
        for key, value
        in pairs
    }

    return fields


def link_index(
    texts: dict[pathlib.Path, str],
) -> LinkIndex:
    """
    Every Markdown link between the files read, and every file a warning callout sits on or names.
    """
    incoming = collections.defaultdict(set)
    pages = collections.defaultdict(set)
    warned = set()

    for path, text in texts.items():
        kind = frontmatter(text).get('type', '')

        for target in LINK.findall(text):
            linked = (path.parent / target).resolve()
            incoming[linked].add(path.resolve())

            if kind in ('concept', 'synthesis'):
                pages[linked].add(path.resolve())

        warned.update(_warned_paths(
            path,
            text,
        ))

    index = LinkIndex(
        incoming=incoming,
        pages=pages,
        warned=warned,
    )

    return index


def live_questions(
    home: pathlib.Path,
) -> set[int]:
    """
    The numbers of the questions RESEARCHER.md still asks; none when there is no charter.
    """
    charter = home / 'RESEARCHER.md'

    if not charter.is_file():

        return set()

    text = _read_text(charter)
    reading = section(
        text,
        'What you are reading for',
    )
    numbers = {
        int(number)
        for number
        in NUMBERED_QUESTION.findall(reading)
    }

    return numbers


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Parse the command line, read the library and print the domain's table.
    """
    _configure_console()
    parsed = _build_parser().parse_args(arguments)
    home = pathlib.Path(parsed.home).resolve()

    if not home.is_dir():
        print(f'no such folder: {parsed.home}', file=sys.stderr)

        return 1

    live = live_questions(home)
    rows = score_notes(
        home,
        parsed.domain,
        live,
    )

    if parsed.csv and rows:
        _write_table(
            pathlib.Path(parsed.csv),
            rows,
        )

    _print_report(
        parsed.domain,
        rows,
        live,
    )

    return 0


def score_notes(
    home: pathlib.Path,
    domain: str,
    live: set[int],
) -> list[dict[str, object]]:
    """
    One row per note of the domain, its keys the columns of the table.
    """
    knowledge = home / 'Knowledge'
    knowledge_files = [
        path
        for path
        in knowledge.rglob('*.md')
        if not path.name.startswith('.')
    ]
    work_files = [
        path
        for folder
        in WORK_FOLDERS
        for path
        in (home / folder).rglob('*.md')
    ]
    texts = {
        path: _read_text(path)
        for path
        in knowledge_files + work_files
    }
    notes = [
        path
        for path
        in knowledge_files
        if path.name != 'INDEX.md'
        and 'local_copy' in frontmatter(texts[path])
    ]
    copies = collections.Counter(
        frontmatter(texts[path])['local_copy']
        for path
        in notes
    )
    index = link_index(texts)
    domain_folder = knowledge / domain
    rows = [
        _note_row(
            home,
            path,
            texts[path],
            index,
            copies,
            live,
        )
        for path
        in sorted(notes)
        if domain_folder in path.parents
    ]

    return rows


def section(
    text: str,
    heading: str,
) -> str:
    """
    The body under a second-level heading, empty when the heading is not there.
    """
    pattern = rf'^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)'
    found = re.search(
        pattern,
        text,
        re.DOTALL | re.MULTILINE,
    )
    body = found.group(1) if found else ''

    return body


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the home, the domain, and an optional table file.
    """
    parser = argparse.ArgumentParser(
        prog='note_value.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'home',
        help='the home folder',
    )
    parser.add_argument(
        'domain',
        help='a folder under Knowledge/',
    )
    parser.add_argument(
        '--csv',
        help='also write the table to this file, outside the home',
    )

    return parser


def _configure_console() -> None:
    """
    Print UTF-8 whatever the console's own encoding is.
    """
    for console_stream in (sys.stdout, sys.stderr):
        try:
            console_stream.reconfigure(
                encoding='utf-8',
                errors='replace',
            )
        except (AttributeError, ValueError):
            pass


def _note_row(
    home: pathlib.Path,
    path: pathlib.Path,
    text: str,
    index: LinkIndex,
    copies: collections.Counter,
    live: set[int],
) -> dict[str, object]:
    """
    What the table says of one note, with its proposed verdict.
    """
    fields = frontmatter(text)
    resolved = path.resolve()
    links = index.incoming.get(resolved, set()) - {resolved}
    pages = index.pages.get(resolved, set())
    why = section(
        text,
        'Why it is here',
    )
    questions = sorted({
        int(number)
        for group
        in QUESTION_MENTION.findall(why)
        for number
        in re.findall(r'\d+', group)
    })
    dead = [
        number
        for number
        in questions
        if live
        and number not in live
    ]
    copy = fields.get('local_copy', 'none')
    has_copy = copy not in ('', 'none')
    source = home / copy if has_copy else None
    on_disk = source is not None and source.exists()
    explicit = source is not None and EXPLICIT_NAME.match(source.stem) is not None
    # The name the note already carries: a book's folder, or a paper's file.
    stem = path.parent.name if (path.parent / 'INDEX.md').exists() else path.stem
    renamed = None if source is None or explicit else source.with_name(stem + source.suffix)
    proposed = '' if renamed is None else renamed.relative_to(home).as_posix()
    tension = resolved in index.warned
    verdict = _verdict(
        tension,
        bool(links),
        bool(pages),
        bool(questions) and not dead,
    )
    missing = 'none' if source is None else 'missing'
    unnamed = '-' if source is None else 'no'
    row = {
        'note': path.relative_to(home / 'Knowledge').as_posix(),
        'links': len(links),
        'pages': len(pages),
        'questions': ','.join(map(str, questions)) or '-',
        'dead_questions': ','.join(map(str, dead)) or '-',
        'tension': 'yes' if tension else '-',
        'source_on_disk': 'yes' if on_disk else missing,
        'source_name_explicit': 'yes' if explicit else unnamed,
        'source': copy,
        'shared_copy': copies[copy] - 1 if has_copy else 0,
        'sensitivity': fields.get('sensitivity', 'open'),
        'verdict': verdict,
        'proposed_name': proposed,
    }

    return row


def _print_report(
    domain: str,
    rows: list[dict[str, object]],
    live: set[int],
) -> None:
    """
    The count by verdict, one line per note, and how to read a verdict.
    """
    counts = collections.Counter(
        row['verdict']
        for row
        in rows
    )
    tallies = ''.join(
        f', {verdict} {count}'
        for verdict, count
        in sorted(counts.items())
    )
    print(f'{domain}: {len(rows)} notes{tallies}')

    if not live:
        print('no numbered questions found in RESEARCHER.md: no question is taken as dead')

    for row in rows:
        line = ' '.join([
            f'{row["verdict"]:9}',
            f'links={row["links"]:<3}',
            f'pages={row["pages"]:<3}',
            f'q={row["questions"]:<7}',
            f'dead={row["dead_questions"]:<4}',
            f'tension={row["tension"]:<3}',
            f'src={row["source_on_disk"]:<7}',
            f'named={row["source_name_explicit"]:<3}',
            row['note'],
        ])
        print(line)

    print('A verdict is a starting point, never a decision; little use alone is no reason to remove a note.')


def _read_text(
    path: pathlib.Path,
) -> str:
    """
    A file's text, with any byte that is not UTF-8 replaced and a byte order mark dropped.
    """
    text = path.read_text(
        encoding='utf-8-sig',
        errors='replace',
    )

    return text


def _unquoted(
    value: str,
) -> str:
    """
    A frontmatter value without its spaces and quotes.
    """
    trimmed = value.strip()

    return trimmed.strip('"')


def _verdict(
    tension: bool,
    linked: bool,
    on_pages: bool,
    served: bool,
) -> str:
    """
    The proposed verdict: a note in a tension is always kept, one nothing links and no live question
    asks for is a candidate.
    """
    if tension or (on_pages and served):

        return 'keep'

    if not linked and not served:

        return 'candidate'

    return 'review'


def _warned_paths(
    path: pathlib.Path,
    text: str,
) -> set[pathlib.Path]:
    """
    What one file's warnings touch: the file itself under a callout, and every note a warning or a
    quoted supersession names.
    """
    blocks = WARNING_BLOCK.findall(text)
    quoted = [
        line
        for line
        in text.splitlines()
        if '[!WARNING]' in line
        or (line.startswith('> ') and 'supersed' in line.lower())
    ]
    warned = {
        (path.parent / target).resolve()
        for passage
        in blocks + quoted
        for target
        in LINK.findall(passage)
    }

    if blocks:
        warned.add(path.resolve())

    return warned


def _write_table(
    target: pathlib.Path,
    rows: list[dict[str, object]],
) -> None:
    """
    The rows as a CSV file, the first row's keys as its header.
    """
    with target.open(
        'w',
        encoding='utf-8',
        newline='',
    ) as table:
        writer = csv.DictWriter(
            table,
            fieldnames=list(rows[0]),
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    sys.exit(main())
