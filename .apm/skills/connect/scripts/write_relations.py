"""
Typed relations between concept pages, written under a `## Related` section on each page.

    uv run --no-project python -I write_relations.py HOME RELATIONS            what would change
    uv run --no-project python -I write_relations.py HOME RELATIONS --write    the pages written
    ... --date DATE    the date `updated` takes, YYYY-MM-DD (default today)

RELATIONS is a file with one relation a line, tab-separated, with no header:

    A_path <TAB> relation <TAB> B_path <TAB> reason

Paths are relative to HOME's Knowledge/ and stay inside it: an absolute path or one holding `..` is
refused. The relation is one of: supports, contradicts, supersedes, part_of, example_of,
same_mechanism. The line is written on page A; `contradicts` and `same_mechanism` hold both ways, so
they are written on page B too. A relation already on a page is skipped. A link whose path holds a
space or a parenthesis is written between angle brackets. `updated` takes the date on each page
changed; nothing else on a page changes. Pages are written with LF line endings.

Every line is checked before any page is written: both pages exist and are concept or synthesis
pages, the relation is one of the six, A is not B, `same_mechanism` joins two domains, and there is
a reason. One bad line stops the run with nothing written.

Exit codes: 0 done, or the count of what would be written · 1 a bad line, nothing written ·
2 a command line it cannot read.
It needs only the standard library.
"""
import argparse
import dataclasses
import datetime
import os
import pathlib
import re
import sys

__all__ = [
    'main',
]

BOTH_WAYS = frozenset({
    'contradicts',
    'same_mechanism',
})
FRONTMATTER = re.compile(
    r'\A---\n(.*?)\n---\n',
    re.DOTALL,
)
LABELS = {
    'contradicts': 'contradicts',
    'example_of': 'example of',
    'part_of': 'part of',
    'same_mechanism': 'same mechanism, other domain',
    'supersedes': 'supersedes',
    'supports': 'supports',
}
PAGE_TYPE = re.compile(
    r'^type:\s*(concept|synthesis)\s*$',
    re.MULTILINE,
)
RELATED_HEADING = re.compile(
    r'^## Related\s*$',
    re.MULTILINE,
)


@dataclasses.dataclass(frozen=True)
class Relation:
    """
    One line of the relations file: page A, the relation, page B and the reason.
    """
    first: str
    kind: str
    reason: str
    second: str


class BadLines(Exception):
    """
    Lines of the relations file that cannot be applied; the run stops with nothing written.
    """


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Check every line, then print what each page gains, writing the pages with `--write`.
    """
    _configure_console()
    parsed = _build_parser().parse_args(arguments)
    knowledge = pathlib.Path(parsed.home).resolve() / 'Knowledge'
    relations_text = pathlib.Path(parsed.relations).read_text(encoding='utf-8-sig')

    try:
        relations = _read_relations(relations_text)
        texts = _read_pages(
            knowledge,
            relations,
        )
    except BadLines as problem:
        print(problem, file=sys.stderr)
        print('Nothing written.', file=sys.stderr)

        return 1

    additions = _additions(
        knowledge,
        relations,
        texts,
    )

    for name in sorted(additions):
        updated = _with_related(
            texts[name],
            additions[name],
            parsed.date,
        )
        print(f'{name}: +{len(additions[name])}')

        if parsed.write:
            (knowledge / name).write_text(
                updated,
                encoding='utf-8',
                newline='\n',
            )

    total = sum(
        len(lines)
        for lines
        in additions.values()
    )
    done = 'written.' if parsed.write else 'would be written; nothing written.'
    print(f'{total} lines on {len(additions)} pages {done}')

    return 0


def _additions(
    knowledge: pathlib.Path,
    relations: dict[int, Relation],
    texts: dict[str, str],
) -> dict[str, list[str]]:
    """
    The new lines each page gains, a relation the page already holds left out.
    """
    additions = {}

    for relation in relations.values():
        pairs = [(relation.first, relation.second)]

        if relation.kind in BOTH_WAYS:
            pairs.append((relation.second, relation.first))

        for here, there in pairs:
            relative = os.path.relpath(
                knowledge / there,
                (knowledge / here).parent,
            )
            link = relative.replace(os.sep, '/')
            title = _title(
                texts[there],
                there,
            )
            start = f'- **{LABELS[relation.kind]}**: [{title}]'
            line = f'{start}({_link_target(link)}) — {relation.reason.rstrip(".")}.'
            # A page written by hand, or before angle brackets, may hold the link as it stands.
            is_there = f'{start}({_link_target(link)})' in texts[here] or f'{start}({link})' in texts[here]

            if is_there or line in additions.get(here, []):
                continue

            additions.setdefault(here, []).append(line)

    return additions


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the home, the relations file, the date, and whether to write.
    """
    parser = argparse.ArgumentParser(
        prog='write_relations.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'home',
        help="the researcher's home",
    )
    parser.add_argument(
        'relations',
        help='the tab-separated relations file',
    )
    parser.add_argument(
        '--write',
        action='store_true',
        help='write the pages; without it, only say what would change',
    )
    parser.add_argument(
        '--date',
        default=datetime.date.today().isoformat(),
        help='the date updated takes, YYYY-MM-DD (default today)',
    )

    return parser


def _configure_console() -> None:
    """
    Print UTF-8 whatever the console's code page, `python -I` included.
    """
    for console_stream in (sys.stdout, sys.stderr):
        try:
            console_stream.reconfigure(
                encoding='utf-8',
                errors='replace',
            )
        except (AttributeError, ValueError):
            pass


def _line_problems(
    number: int,
    relation: Relation,
) -> list[str]:
    """
    What is wrong with a line before any page is opened.
    """
    first_domain = relation.first.split('/')[0]
    second_domain = relation.second.split('/')[0]
    checks = [
        (
            relation.kind not in LABELS,
            f'{relation.kind} is not one of the six relations',
        ),
        (
            relation.first == relation.second,
            'a page cannot relate to itself',
        ),
        (
            relation.kind == 'same_mechanism' and first_domain == second_domain,
            'same_mechanism joins two domains',
        ),
        (
            not relation.reason,
            'no reason',
        ),
    ]
    problems = [
        f'line {number}: {problem}'
        for applies, problem
        in checks
        if applies
    ]

    return problems


def _link_target(
    link: str,
) -> str:
    """
    A path as a markdown link's target: what a reader would take for an anchor, a query or an escape
    percent-encoded, and angle brackets around a path with a space or a parenthesis.
    """
    encoded = link.replace('%', '%25').replace('#', '%23')
    safe = encoded.replace('?', '%3F')
    needs_brackets = any(
        character in safe
        for character
        in ' ()'
    )
    target = f'<{safe}>' if needs_brackets else safe

    return target


def _page_name(
    cell: str,
) -> str:
    """
    A page's path as written in one way: forward slashes, no `./`.
    """
    forward = cell.replace('\\', '/')
    name = pathlib.PurePosixPath(forward).as_posix()

    return name


def _page_problem(
    knowledge: pathlib.Path,
    name: str,
    texts: dict[str, str],
) -> str | None:
    """
    Why a page cannot take a relation, or None when it can; a page that can is added to `texts`.
    """
    given = pathlib.PurePosixPath(name)

    if given.is_absolute() or '..' in given.parts or ':' in name:

        return f'{name} is not a path inside Knowledge/'

    if name in texts:

        return None

    page = knowledge / name

    if not page.is_file():

        return f'no page {name}'

    text = page.read_text(encoding='utf-8-sig')
    front = FRONTMATTER.match(text)

    if front is None or PAGE_TYPE.search(front.group(1)) is None:

        return f'{name} is not a concept or synthesis page'

    texts[name] = text

    return None


def _read_pages(
    knowledge: pathlib.Path,
    relations: dict[int, Relation],
) -> dict[str, str]:
    """
    The text of every page the lines name; every problem of every line raised at once.
    """
    texts = {}
    problems = []

    for number, relation in relations.items():
        problems.extend(_line_problems(
            number,
            relation,
        ))

        for name in (relation.first, relation.second):
            problem = _page_problem(
                knowledge,
                name,
                texts,
            )

            if problem is not None:
                problems.append(f'line {number}: {problem}')

    if problems:
        message = '\n'.join(problems)

        raise BadLines(message)

    return texts


def _read_relations(
    text: str,
) -> dict[int, Relation]:
    """
    The relations of the file, each by its line number; a line without four fields stops the run.
    """
    rows = {
        number: [
            cell.strip()
            for cell
            in line.split('\t')
        ]
        for number, line
        in enumerate(text.splitlines(), 1)
        if line.strip()
    }
    problems = [
        f'line {number}: four tab-separated fields are needed'
        for number, cells
        in rows.items()
        if len(cells) != 4
    ]

    if problems:
        message = '\n'.join(problems)

        raise BadLines(message)

    relations = {
        number: Relation(
            first=_page_name(cells[0]),
            kind=cells[1],
            reason=cells[3],
            second=_page_name(cells[2]),
        )
        for number, cells
        in rows.items()
    }

    return relations


def _title(
    text: str,
    name: str,
) -> str:
    """
    A page's first heading, or its file name in words when it has none.
    """
    found = re.search(
        r'^# (.+)$',
        text,
        re.MULTILINE,
    )
    stem = pathlib.PurePosixPath(name).stem
    in_words = stem.replace('_', ' ')
    title = found.group(1).strip() if found else in_words

    return title


def _with_related(
    text: str,
    added: list[str],
    date: str,
) -> str:
    """
    A page's text with the lines at the end of its Related section, made when it has none, and
    `updated` set to the date.
    """
    block = '\n'.join(added)
    parts = RELATED_HEADING.split(
        text,
        maxsplit=1,
    )

    if len(parts) == 2:
        following = re.search(
            r'^## ',
            parts[1],
            re.MULTILINE,
        )
        cut = following.start() if following else len(parts[1])
        body = parts[1][:cut].rstrip()
        rest = parts[1][cut:]
        separated_rest = f'\n{rest}' if rest else ''
        related = f'{parts[0]}## Related\n{body}\n{block}\n{separated_rest}'
    else:
        stripped = text.rstrip('\n')
        related = f'{stripped}\n\n## Related\n\n{block}\n'

    dated = re.sub(
        r'^updated:.*$',
        f'updated: {date}',
        related,
        count=1,
        flags=re.MULTILINE,
    )

    return dated


if __name__ == '__main__':
    sys.exit(main())
