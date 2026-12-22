"""
Move a researcher's home from its folders of before 2.0 to `Work/`, with nothing lost and a way back.

    uv run --no-project python -I migrate_home.py HOME            the plan; nothing is changed
    uv run --no-project python -I migrate_home.py HOME --write    the move
    uv run --no-project python -I migrate_home.py HOME --undo     the home as it was before the move

What moves, a name already taken becoming `<name>-mine`:

    Philosophy/HOW-I-WORK.md, HOW-I-INVEST.md    copied word for word into RESEARCHER.md, under
                                                 `## How I work` and `## How I invest`; the files
                                                 themselves go to Work/How_My_View_Changed/
    the rest of Philosophy/, Evolution/ included Work/How_My_View_Changed/
    Studies/<name>                               Work/<name>
    Lessons/<topic>                              Work/<topic>_Lessons
    Briefs/                                      Work/Briefs/, kept out of git
    Projects/, of a home before 0.10.0           as Studies/, and Projects/Teach/<topic> as a lesson

`Portfolio/`, `Sources/` and `Extracts/` are never touched. Links between the home's own Markdown
files are pointed at the new places; no other word of a file changes. A file is never written over.

Before anything moves, the saved version is tagged `before-2.0` and each file's SHA-256 is kept,
files git ignores included. Afterwards every file is looked for and compared; when one is missing or
differs in more than a link, the home is put back as it was. What --undo needs is kept inside
`.git/`. What was written in `Work/` after the move stays there, and --undo names it.

It saves no version and sends nothing: the one who runs it does. Exit codes: 0 done, or the plan
shown · 1 refused, or put back, the reason on the error stream · 2 a command line it cannot read.
It needs only the standard library and git.
"""
import argparse
import dataclasses
import hashlib
import itertools
import json
import os
import pathlib
import posixpath
import re
import shutil
import subprocess
import sys
import urllib.parse

__all__ = [
    'Refusal',
    'main',
]

BRIEFS_IGNORED = '\n# Personal and daily: the briefs stay on this machine\nWork/Briefs/\n'
FOLDERS_NOT_READ = frozenset({
    '.agents',
    '.claude',
    '.codex',
    '.cursor',
    '.extracts',
    '.git',
    '.venv',
    'Extracts',
    '__pycache__',
    'apm_modules',
})
FILE_ENDINGS = frozenset({
    '.csv',
    '.html',
    '.md',
    '.txt',
})
FILES_NOT_EDITED = (
    '.',
    'Portfolio/',
    'Sources/',
)
INLINE_LINK = re.compile(r'\]\((?P<inside>[^()\n]*(?:\([^()\n]*\)[^()\n]*)*)\)')
LINK_TITLE = re.compile(r'^(?P<target><[^>\n]*>|.*?)(?P<title>\s+["\'].*["\']\s*)?$')
OLD_FOLDERS = (
    'Briefs',
    'Lessons',
    'Philosophy',
    'Projects',
    'Studies',
)
REFERENCE_LINK = re.compile(
    r'^(?P<label>\[[^\]\n]+\]:[ \t]*)(?P<target><[^>\n]*>|[^\s]*[./][^\s]*)',
    re.MULTILINE,
)
# The files of the owner's view, and the section of RESEARCHER.md each one becomes.
SECTIONS = {
    'Philosophy/HOW-I-WORK.md': 'How I work',
    'Philosophy/HOW-I-INVEST.md': 'How I invest',
}
STATE_NAME = 'kaxanuk-before-2.0'
TAG = 'before-2.0'
URL_SCHEME = re.compile(r'^[A-Za-z][A-Za-z0-9+.-]+:')
VIEW_FOLDER = 'Work/How_My_View_Changed'


class Refusal(Exception):
    """
    Why nothing was done, in words the owner reads.
    """


@dataclasses.dataclass(frozen=True)
class Plan:
    """
    What a migration does, every path relative to the home with forward slashes.
    """
    edits: dict[str, bytes]
    folders: dict[str, str]
    moves: dict[str, str]
    notes: list[str]
    removals: list[str]


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Show the plan, carry it out, or undo it.
    """
    _configure_console()
    options = _build_parser().parse_args(arguments)
    home = options.home.resolve()

    try:
        _check_home(home)
        lines = _undo(home) if options.undo else _migrate(
            home,
            options.write,
        )
    except Refusal as refusal:
        print(
            refusal,
            file=sys.stderr,
        )

        return 1

    for line in lines:
        print(line)

    return 0


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the home, and whether to write or to undo.
    """
    parser = argparse.ArgumentParser(
        prog='migrate_home.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'home',
        type=pathlib.Path,
        help='the folder that holds RESEARCHER.md',
    )
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument(
        '--write',
        action='store_true',
        help='carry the plan out; without it, only show it',
    )
    choice.add_argument(
        '--undo',
        action='store_true',
        help='put the home back as it was before the move',
    )

    return parser


def _carry_out(
    home: pathlib.Path,
    plan: Plan,
) -> None:
    """
    Move the files, write the edited ones, and take away the folders left empty.
    """
    for source, destination in plan.moves.items():
        _move(
            home,
            source,
            destination,
        )

    for name, content in plan.edits.items():
        (home / name).write_bytes(content)

    for name in plan.removals:
        (home / name).unlink()

    _drop_empty_folders(home)


def _carry_out_and_compare(
    home: pathlib.Path,
    plan: Plan,
    before: dict[str, str],
) -> list[str]:
    """
    Carry the plan out, and say what did not come out right: nothing when it all did.
    """
    try:
        _carry_out(
            home,
            plan,
        )
        wrong = _wrong_files(
            home,
            plan,
            before,
        )
    except OSError as error:

        return [str(error)]

    return wrong


def _check_home(
    home: pathlib.Path,
) -> None:
    """
    Refuse a folder that is no home, or that keeps no saved versions.
    """
    if not (home / 'RESEARCHER.md').is_file():
        message = f'{home} holds no RESEARCHER.md: it is not a researcher\'s home'

        raise Refusal(message)

    saved = _git(
        home,
        'rev-parse',
        '--verify',
        '-q',
        'HEAD',
    )

    if saved.returncode:
        unsaved_home = 'the home keeps no saved version yet, so there would be no way back: save one first'

        raise Refusal(unsaved_home)

    top = _git(
        home,
        'rev-parse',
        '--show-toplevel',
    )
    top_folder = pathlib.Path(top.stdout.strip())

    if top_folder.resolve() != home:
        other_owner = f'the saved versions belong to {top_folder}, not to this home: nothing was touched'

        raise Refusal(other_owner)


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


def _digest(
    content: bytes,
) -> str:
    """
    The SHA-256 of some bytes.
    """
    digest = hashlib.sha256(content).hexdigest()

    return digest


def _digests(
    home: pathlib.Path,
) -> dict[str, str]:
    """
    The SHA-256 of every file of the home, the ones git ignores included, caches left aside.
    """
    digests = {
        name: _file_digest(home / name)
        for name
        in _files(home)
    }

    return digests


def _drop_empty_folders(
    home: pathlib.Path,
) -> None:
    """
    Take away each old folder, or folder inside it, that holds nothing.
    """
    for old in OLD_FOLDERS:
        root = home / old
        inside = sorted(
            root.rglob('*'),
            reverse=True,
        )

        _drop_when_empty([
            *inside,
            root,
        ])


def _drop_when_empty(
    folders: list[pathlib.Path],
) -> None:
    """
    Take away each folder that holds nothing, in the order given: the deepest first.
    """
    for folder in folders:
        if not folder.is_dir():
            continue

        inside = list(folder.iterdir())

        if not inside:
            folder.rmdir()


def _edited_links(
    home: pathlib.Path,
    moves: dict[str, str],
    folders: dict[str, str],
    notes: list[str],
) -> dict[str, bytes]:
    """
    The new content of each Markdown file whose links lead somewhere else after the move, by its new
    path. `Sources/` and `Portfolio/` are never edited.
    """
    edits = {}

    for name in _files(home):
        if not name.endswith('.md') or name.startswith(FILES_NOT_EDITED):
            continue

        original = (home / name).read_bytes()
        destination = moves.get(name, name)

        try:
            text = original.decode('utf-8')
        except UnicodeDecodeError:
            notes.append(f'{name} is not UTF-8 text: its links, if it has any, are left as they are')
            continue

        relinked = _relinked(
            text,
            posixpath.dirname(name),
            posixpath.dirname(destination),
            moves | folders,
        )

        if relinked != text:
            edits[destination] = relinked.encode('utf-8')

    return edits


def _file_digest(
    path: pathlib.Path,
) -> str:
    """
    The SHA-256 of a file's bytes.
    """
    content = path.read_bytes()
    digest = _digest(content)

    return digest


def _files(
    home: pathlib.Path,
) -> list[str]:
    """
    Every file of the home by its relative path, installed copies and caches left aside.
    """
    names = []

    for folder, inside, files in os.walk(home):
        inside[:] = sorted(
            name
            for name
            in inside
            if name not in FOLDERS_NOT_READ
        )
        relative = pathlib.Path(folder).relative_to(home)
        names.extend(
            (relative / name).as_posix()
            for name
            in sorted(files)
        )

    return names


def _folder_moves(
    home: pathlib.Path,
) -> dict[str, str]:
    """
    Each file or folder that moves whole, and where it goes, a name taken becoming `<name>-mine`.
    """
    wanted = {}

    for study in _inside(home / 'Studies'):
        wanted[f'Studies/{study}'] = f'Work/{study}'

    for topic in _inside(home / 'Lessons'):
        wanted[f'Lessons/{topic}'] = f'Work/{topic}_Lessons'

    for topic in _inside(home / 'Projects' / 'Teach'):
        wanted[f'Projects/Teach/{topic}'] = f'Work/{topic}_Lessons'

    for project in _inside(home / 'Projects'):
        if project != 'Teach':
            wanted[f'Projects/{project}'] = f'Work/{project}'

    for brief in _inside(home / 'Briefs'):
        wanted[f'Briefs/{brief}'] = f'Work/Briefs/{brief}'

    for part in _inside(home / 'Philosophy'):
        if part != 'Evolution':
            wanted[f'Philosophy/{part}'] = f'{VIEW_FOLDER}/{part}'

    for step in _inside(home / 'Philosophy' / 'Evolution'):
        wanted[f'Philosophy/Evolution/{step}'] = f'{VIEW_FOLDER}/{step}'

    moves = {}
    taken = set()

    for source, destination in wanted.items():
        free = _free_name(
            home,
            destination,
            taken,
        )
        taken.add(free.casefold())
        moves[source] = free

    return moves


def _free_name(
    home: pathlib.Path,
    destination: str,
    taken: set[str],
) -> str:
    """
    A path nothing holds: the one wanted, or else `<name>-mine`, `<name>-mine-2` and so on.
    """
    wanted = pathlib.PurePosixPath(destination)
    endings = [
        '',
        '-mine',
        *(
            f'-mine-{number}'
            for number
            in range(2, 100)
        ),
    ]
    # A folder's name may hold a dot, so only a known file's ending is one.
    suffix = wanted.suffix if wanted.suffix in FILE_ENDINGS else ''
    stem = wanted.name.removesuffix(suffix)

    for ending in endings:
        candidate = (wanted.parent / f'{stem}{ending}{suffix}').as_posix()

        if candidate.casefold() not in taken and not (home / candidate).exists():

            return candidate

    message = f'no free name was found for {destination}'

    raise Refusal(message)


def _git(
    home: pathlib.Path,
    *arguments: str,
) -> subprocess.CompletedProcess:
    """
    Run one git command in the home and give back what git answered.
    """
    command = [
        'git',
        '-C',
        str(home),
        '-c',
        'core.quotepath=false',
        *arguments,
    ]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            encoding='utf-8',
            errors='replace',
            check=False,
        )
    except FileNotFoundError as exception:
        message = 'git was not found on this computer; install it first'

        raise Refusal(message) from exception

    return completed


def _inside(
    folder: pathlib.Path,
) -> list[str]:
    """
    The names directly inside a folder, its `.gitkeep` left aside; none when it is not there.
    """
    names = sorted(
        path.name
        for path
        in folder.iterdir()
        if path.name != '.gitkeep'
    ) if folder.is_dir() else []

    return names


def _migrate(
    home: pathlib.Path,
    write: bool,
) -> list[str]:
    """
    The plan's lines; with `write`, the plan carried out, checked, and put back when it is not right.
    """
    plan = _plan(home)

    if not plan.moves and not plan.removals:

        return ['nothing to move: the home already keeps its work in Work/']

    verb = 'moved' if write else 'would move'
    lines = [
        *(
            f'{verb}: {source} -> {destination}'
            for source, destination
            in plan.folders.items()
        ),
        *(
            f'note: {note}'
            for note
            in plan.notes
        ),
    ]
    linked = sum(
        1
        for name
        in plan.edits
        if name not in {'RESEARCHER.md', '.gitignore'}
    )
    summary = f'{len(plan.moves)} files, links pointed at their new place in {linked}'

    if not write:

        return [*lines, f'{summary}; nothing was changed']

    before = _digests(home)
    state_folder = _state_folder(home)

    if state_folder.exists():
        message = f'an earlier move is still on record in {state_folder}: undo it first, or remove that folder'

        raise Refusal(message)

    unsaved = _git(
        home,
        'status',
        '--porcelain',
        '--untracked-files=no',
    ).stdout.strip()

    if unsaved:
        unsaved_work = f'something is not saved yet; save it first, so there is a way back:\n{unsaved}'

        raise Refusal(unsaved_work)

    tag = _tag(home)
    _remember(
        home,
        plan,
        before,
        tag,
    )

    wrong = _carry_out_and_compare(
        home,
        plan,
        before,
    )

    if wrong:
        _undo(home)
        listed = '\n'.join(wrong)
        put_back = f'put back as it was, because this did not come out right:\n{listed}'

        raise Refusal(put_back)

    return [
        *lines,
        f'{summary}. Every file was found after the move and compared.',
        f'The version before it is tagged {tag}; --undo puts the home back.',
    ]


def _move(
    home: pathlib.Path,
    source: str,
    destination: str,
) -> None:
    """
    Move one file, never over another.
    """
    target = home / destination

    if target.exists():
        message = f'{destination} exists already'

        raise FileExistsError(message)

    target.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    shutil.move(
        home / source,
        target,
    )


def _new_target(
    written: str,
    old_folder: str,
    new_folder: str,
    places: dict[str, str],
) -> str:
    """
    A link's target after the move, exactly as written when it still leads to the same file.
    """
    bracketed = written.startswith('<') and written.endswith('>')
    bare = written[1:-1] if bracketed else written
    path, mark, anchor = bare.partition('#')

    if not path or path.startswith('/') or URL_SCHEME.match(path):

        return written

    encoded = '%' in path
    plain = urllib.parse.unquote(path) if encoded else path
    joined = posixpath.join(
        old_folder,
        plain.replace('\\', '/'),
    )
    old_place = posixpath.normpath(joined)
    new_place = _place_after(
        old_place,
        places,
    )

    if new_place == old_place and old_folder == new_folder:

        return written

    # Both sides hang from one made-up root, so a path that leaves the home keeps its way out.
    root = '/a/b/c/d/e/f'
    relative = posixpath.relpath(
        posixpath.normpath(f'{root}/{new_place}'),
        posixpath.normpath(f'{root}/{new_folder}'),
    )
    ending = '/' if plain.endswith('/') else ''
    spelled = urllib.parse.quote(
        relative,
        safe="/,'&=+!@~",
    ) if encoded else relative
    needs_brackets = bracketed or any(
        character in spelled
        for character
        in ' ()'
    )
    whole = f'{spelled}{ending}{mark}{anchor}'
    target = f'<{whole}>' if needs_brackets else whole

    return target


def _place_after(
    place: str,
    places: dict[str, str],
) -> str:
    """
    Where a path is after the move: its own entry, or else that of the closest folder that holds it.
    """
    holders = [
        parent.as_posix()
        for parent
        in pathlib.PurePosixPath(place).parents
    ]

    for holder in [place, *holders]:
        if holder in places:
            rest = place[len(holder):]

            return f'{places[holder]}{rest}'

    return place


def _plan(
    home: pathlib.Path,
) -> Plan:
    """
    Everything a migration of this home does, worked out without touching it.
    """
    folders = _folder_moves(home)
    notes = []
    moves = {}

    for source, destination in folders.items():
        inside = [
            path
            for path
            in (home / source).rglob('*')
            if path.is_file()
        ] if (home / source).is_dir() else [home / source]

        for path in inside:
            name = path.relative_to(home).as_posix()
            moves[name] = f'{destination}{name[len(source):]}'

    removals = [
        name
        for name
        in _files(home)
        if name.endswith('/.gitkeep')
        and name.split('/')[0] in OLD_FOLDERS
        and name not in moves
    ]
    places = folders | {
        'Briefs': 'Work/Briefs',
        'Lessons': 'Work',
        'Philosophy': VIEW_FOLDER,
        'Philosophy/Evolution': VIEW_FOLDER,
        'Projects': 'Work',
        'Studies': 'Work',
    }
    edits = _edited_links(
        home,
        moves,
        places,
        notes,
    )
    researcher = _researcher_after(
        home,
        edits,
        places,
        notes,
    )

    if researcher != (home / 'RESEARCHER.md').read_bytes():
        edits['RESEARCHER.md'] = researcher

    ignored = _git(
        home,
        'check-ignore',
        '-q',
        'Work/Briefs/day.md',
    )
    rules = home / '.gitignore'

    if ignored.returncode:
        kept = rules.read_bytes() if rules.is_file() else b''
        ending = b'' if kept.endswith(b'\n') or not kept else b'\n'
        edits['.gitignore'] = kept + ending + BRIEFS_IGNORED.encode('utf-8')

    if (home / 'Portfolio').is_dir():
        notes.append('Portfolio/ stays where it is, untouched')

    plan = Plan(
        edits=edits,
        folders=folders,
        moves=moves,
        notes=notes,
        removals=removals,
    )

    return plan


def _relinked(
    text: str,
    old_folder: str,
    new_folder: str,
    places: dict[str, str],
) -> str:
    """
    A file's text with each link pointed at the same file's new place, and nothing else changed.
    """
    words = _words_between_targets(text)
    targets = [
        _new_target(
            text[start:end],
            old_folder,
            new_folder,
            places,
        )
        for start, end
        in _target_spans(text)
    ]
    pieces = [
        f'{word}{target}'
        for word, target
        in itertools.zip_longest(
            words,
            targets,
            fillvalue='',
        )
    ]
    relinked = ''.join(pieces)

    return relinked


def _remember(
    home: pathlib.Path,
    plan: Plan,
    before: dict[str, str],
    tag: str,
) -> None:
    """
    Keep inside `.git/` what --undo needs: the moves, the digests, and each file about to change.
    """
    folder = _state_folder(home)
    back = {
        destination: source
        for source, destination
        in plan.moves.items()
    }
    changed = [
        back.get(name, name)
        for name
        in plan.edits
        if (home / back.get(name, name)).is_file()
    ]

    for name in [*changed, *plan.removals]:
        copy = folder / 'files' / name
        copy.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        shutil.copyfile(
            home / name,
            copy,
        )

    folder.mkdir(
        parents=True,
        exist_ok=True,
    )
    state = {
        'before': before,
        'created': sorted(
            name
            for name
            in plan.edits
            if back.get(name, name) not in before
        ),
        'edited': {
            name: _digest(content)
            for name, content
            in plan.edits.items()
        },
        'moves': plan.moves,
        'removals': plan.removals,
        'tag': tag,
    }
    written = json.dumps(
        state,
        ensure_ascii=False,
        indent=1,
    )
    (folder / 'state.json').write_text(
        written,
        encoding='utf-8',
    )


def _researcher_after(
    home: pathlib.Path,
    edits: dict[str, bytes],
    places: dict[str, str],
    notes: list[str],
) -> bytes:
    """
    RESEARCHER.md with its links pointed right and the owner's view under its two sections, their
    words untouched and their headings one level down.
    """
    current = edits.get(
        'RESEARCHER.md',
        (home / 'RESEARCHER.md').read_bytes(),
    )
    text = current.decode('utf-8')
    line_end = '\r\n' if '\r\n' in text else '\n'
    sections = []

    for name, heading in SECTIONS.items():
        path = home / name

        if not path.is_file():
            continue

        there = re.search(
            rf'^## {heading}[ \t]*\r?$',
            text,
            re.MULTILINE,
        )

        if there:
            notes.append(f'RESEARCHER.md has {heading} already: {name} is kept, and not copied there')
            continue

        relinked = _relinked(
            path.read_text(encoding='utf-8-sig'),
            'Philosophy',
            '',
            places,
        )
        body = re.sub(
            r'\A\s*# .*\n',
            '',
            relinked,
        )
        lowered = re.sub(
            r'^(#+ )',
            r'#\1',
            body,
            flags=re.MULTILINE,
        ).strip()

        if lowered:
            sections.append(f'## {heading}\n\n{lowered}\n')

    if not sections:

        return current

    added = '\n'.join(sections)
    place = re.search(
        r'^## Non-negotiables',
        text,
        re.MULTILINE,
    )
    position = place.start() if place else len(text)
    gap = '' if place or text.endswith('\n') else '\n'
    block = f'{gap}{added}\n' if place else f'{gap}\n{added}'
    added_block = re.sub(
        r'\r?\n',
        line_end,
        block,
    )
    whole = f'{text[:position]}{added_block}{text[position:]}'
    after = whole.encode('utf-8')

    return after


def _restore_edited(
    home: pathlib.Path,
    state: dict,
    kept: pathlib.Path,
) -> list[str]:
    """
    Give each file the move edited its first content back; one the owner changed since is kept beside
    it, under a name of its own.
    """
    lines = []
    back = {
        destination: source
        for source, destination
        in state['moves'].items()
    }

    for name, digest in state['edited'].items():
        first_name = back.get(name, name)
        now = home / first_name
        original = kept / first_name
        found = _file_digest(now) if now.is_file() else None
        same = found == digest

        if found is not None and found == state['before'].get(first_name):
            continue

        if found is not None and not same:
            beside = now.with_name(f'{now.stem}-after-2.0{now.suffix}')
            relative = beside.relative_to(home)
            aside = _free_name(
                home,
                relative.as_posix(),
                set(),
            )
            now.rename(home / aside)
            lines.append(f'kept as {aside}: {first_name}, which changed after the move')

        if name in state['created']:
            if same:
                now.unlink()

            continue

        shutil.copyfile(
            original,
            now,
        )

    return lines


def _state_folder(
    home: pathlib.Path,
) -> pathlib.Path:
    """
    The folder inside the home's git folder that holds what --undo needs.
    """
    answered = _git(
        home,
        'rev-parse',
        '--absolute-git-dir',
    )
    folder = pathlib.Path(answered.stdout.strip()) / STATE_NAME

    return folder


def _tag(
    home: pathlib.Path,
) -> str:
    """
    Tag the saved version, under `before-2.0` or, when an earlier try holds it, the next free name.
    """
    names = [
        TAG,
        *(
            f'{TAG}-{number}'
            for number
            in range(2, 100)
        ),
    ]

    for name in names:
        taken = _git(
            home,
            'rev-parse',
            '-q',
            '--verify',
            f'refs/tags/{name}',
        )

        if taken.returncode:
            made = _git(
                home,
                'tag',
                name,
            )

            if made.returncode:
                break

            return name

    message = 'the saved version could not be tagged, so nothing was moved'

    raise Refusal(message)


def _target_spans(
    text: str,
) -> list[tuple[int, int]]:
    """
    Where each link's target starts and ends in a text, in order, a link's title left out.
    """
    spans = []

    for link in INLINE_LINK.finditer(text):
        inside = LINK_TITLE.match(link.group('inside'))

        if inside is not None:
            start = link.start('inside')
            length = len(inside.group('target'))
            spans.append((start, start + length))

    spans.extend(
        link.span('target')
        for link
        in REFERENCE_LINK.finditer(text)
    )
    ordered = sorted(spans)

    return ordered


def _undo(
    home: pathlib.Path,
) -> list[str]:
    """
    Put every file back where it was, name what cannot be, and what was written since.
    """
    folder = _state_folder(home)
    record = folder / 'state.json'

    if not record.is_file():
        message = 'no move is on record in this home: there is nothing to undo'

        raise Refusal(message)

    state = json.loads(record.read_text(encoding='utf-8'))
    lines = []

    for source, destination in state['moves'].items():
        moved = home / destination

        if moved.is_file() and not (home / source).exists():
            _move(
                home,
                destination,
                source,
            )

    lines.extend(_restore_edited(
        home,
        state,
        folder / 'files',
    ))

    for name in state['removals']:
        kept = home / name
        kept.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        shutil.copyfile(
            folder / 'files' / name,
            kept,
        )

    after = _digests(home)
    lines.extend(
        f'not found, and not put back: {name}; the version tagged {state["tag"]} may hold it'
        for name
        in state['before']
        if name not in after
    )
    lines.extend(
        f'written after the move, left where it is: {name}'
        for name
        in after
        if name.startswith('Work/') and name not in state['before']
    )
    work = home / 'Work'
    inside = sorted(
        work.rglob('*'),
        reverse=True,
    )

    _drop_when_empty([
        *inside,
        work,
    ])
    shutil.rmtree(folder)
    same = sum(
        1
        for name, digest
        in state['before'].items()
        if after.get(name) == digest
    )
    lines.append(f'put back: {same} of {len(state["before"])} files are as they were before the move')

    return lines


def _words_between_targets(
    text: str,
) -> list[str]:
    """
    A text cut at its links' targets, the targets left out: one piece more than there are links.
    """
    spans = _target_spans(text)
    starts = [
        0,
        *(
            end
            for _, end
            in spans
        ),
    ]
    ends = [
        *(
            start
            for start, _
            in spans
        ),
        len(text),
    ]
    words = [
        text[start:end]
        for start, end
        in zip(
            starts,
            ends,
            strict=True,
        )
    ]

    return words


def _wrong_files(
    home: pathlib.Path,
    plan: Plan,
    before: dict[str, str],
) -> list[str]:
    """
    Each file of before the move that is not there after it, or that differs in more than a link.
    """
    after = _digests(home)
    kept = _state_folder(home) / 'files'
    wrong = []

    for name, digest in before.items():
        if name in plan.removals:
            continue

        place = plan.moves.get(name, name)

        if place not in after:
            wrong.append(f'{name} is not at {place}')
        elif place in {'RESEARCHER.md', '.gitignore'} or after[place] == digest:
            continue
        else:
            copy = kept / name
            original = copy.read_bytes() if copy.is_file() else b''
            now = (home / place).read_bytes()
            first_words = _words_between_targets(original.decode('utf-8'))

            if first_words != _words_between_targets(now.decode('utf-8')):
                wrong.append(f'{place} differs from {name} in more than a link')

    return wrong


if __name__ == '__main__':
    sys.exit(main())
