"""
Compare the project documents a home holds with each project's own README and CHANGELOG.

    python -I project_status.py <home> <root> [<root> ...]
    python -I project_status.py <home> <root> --notes <folder> --json

A root is a folder of projects or one project's folder; a project is a folder with a README.md or a
CHANGELOG.md at its root. The home's copies are read from Sources/Projects/, or from --notes, a
folder given by its path under the home or in full.

It reads only, and never a project's code: the names of folders and files, each project's README.md
and CHANGELOG.md (a README.md also up to three folders down), and, where the project is a git
repository, its last commit's date and how many files are uncommitted. For each document the home
already follows it reports the project's version, the copies held, the version each is at, and what
to do: nothing, bring the new copy, or fold several copies into one.

Exit codes: 0 reported, a missing root named on one line · 1 the home has no folder of project notes
· 2 the command line cannot be read.
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys

__all__ = []

DEFAULT_NOTES = 'Sources/Projects'
DOCUMENTS = (
    'README',
    'CHANGELOG',
)
LOOSE_COPY = re.compile(r'_(README|CHANGELOG)(_|\.)')
NESTED_PATTERNS = (
    '*/README.md',
    '*/*/README.md',
    '*/*/*/README.md',
)
SKIPPED_FOLDERS = frozenset({
    '__pycache__',
    'node_modules',
    'site-packages',
})
VERSION = re.compile(
    r'^##\s+\[?v?(\d+\.\d+\.\d+)\]?',
    re.MULTILINE,
)


def git_line(
    folder: pathlib.Path,
) -> str:
    """
    One line on a project's repository: its last commit's date and what is uncommitted.
    """
    if not (folder / '.git').exists():

        return 'not a git repository'

    last_commit = _git_output(
        folder,
        [
            'log',
            '-1',
            '--format=%cs',
        ],
    )
    changes = _git_output(
        folder,
        [
            'status',
            '--porcelain',
        ],
    )

    if changes is None:

        return 'git could not read it'

    committed = f'last commit {last_commit.strip()}' if last_commit else 'no commit yet'
    change_count = len(changes.splitlines())
    state = f'{change_count} uncommitted' if change_count else 'nothing uncommitted'

    return f'{committed}, {state}'


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Parse the command line, compare every followed document and print the result.
    """
    _configure_console()
    parsed = _build_parser().parse_args(arguments)
    notes_folder = pathlib.Path(parsed.home) / parsed.notes

    if not notes_folder.is_dir():
        print(f'no folder of project notes: {notes_folder.as_posix()}')

        return 1

    roots = [
        pathlib.Path(root)
        for root
        in parsed.roots
    ]
    warning_stream = sys.stderr if parsed.json else sys.stdout

    for root in roots:
        if not root.is_dir():
            print(f'no such folder: {root.as_posix()}', file=warning_stream)

    present = [
        root
        for root
        in roots
        if root.is_dir()
    ]
    rows = status_rows(
        notes_folder,
        projects(present),
    )

    if parsed.json:
        report = json.dumps(
            rows,
            ensure_ascii=False,
            indent=1,
        )
        print(report)
    else:
        _print_report(
            notes_folder,
            rows,
        )

    return 0


def projects(
    roots: list[pathlib.Path],
) -> dict[str, pathlib.Path]:
    """
    Every project under the roots, keyed by its folder's name in plain form; the first of a name wins.
    """
    candidates = [
        folder
        for root
        in roots
        for folder
        in [root] + _subfolders(root)
    ]
    found = {}

    for folder in candidates:
        has_document = (folder / 'CHANGELOG.md').is_file() or (folder / 'README.md').is_file()

        if has_document:
            found.setdefault(
                _plain_key(folder.resolve().name),
                folder,
            )

    return found


def status_rows(
    notes_folder: pathlib.Path,
    found: dict[str, pathlib.Path],
) -> list[dict[str, object]]:
    """
    One row per document the home follows, its keys those of the JSON output.
    """
    files = sorted(
        path
        for path
        in notes_folder.iterdir()
        if path.is_file()
    )
    rows = [
        row
        for project_key, folder
        in sorted(found.items())
        for row
        in _project_rows(
            project_key,
            folder,
            files,
        )
    ]

    return rows


def version_of(
    path: pathlib.Path,
) -> str | None:
    """
    The newest version a changelog's headings name, or None.
    """
    if not path.is_file():

        return None

    text = path.read_text(
        encoding='utf-8',
        errors='replace',
    )
    found = VERSION.search(text)
    version = found.group(1) if found else None

    return version


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the home, the roots of projects, the notes folder and the output's form.
    """
    parser = argparse.ArgumentParser(
        prog='project_status.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'home',
        help='the home folder',
    )
    parser.add_argument(
        'roots',
        nargs='+',
        help="folders of projects, or projects' folders",
    )
    parser.add_argument(
        '--notes',
        default=DEFAULT_NOTES,
        help='the folder of project notes (default Sources/Projects, under the home)',
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='print the rows as JSON',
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


def _digest(
    path: pathlib.Path,
) -> str:
    """
    A file's fingerprint, the same whichever its line endings.
    """
    content = path.read_bytes()
    unified = content.replace(b'\r\n', b'\n')

    return hashlib.sha256(unified).hexdigest()


def _document_row(
    folder: pathlib.Path,
    document: str,
    held: list[pathlib.Path],
) -> dict[str, object]:
    """
    What to do with the copies of one root document.
    """
    source = folder / f'{document}.md'
    current = version_of(folder / 'CHANGELOG.md')
    fingerprint = _digest(source)
    same = [
        copy
        for copy
        in held
        if _digest(copy) == fingerprint
    ]
    held_versions = [
        version_of(copy) if document == 'CHANGELOG' else None
        for copy
        in held
    ]
    up_to_date = [
        version
        for version
        in held_versions
        if _version_key(version) >= _version_key(current)
    ]
    behind = document == 'CHANGELOG' and not up_to_date

    if same and len(held) == 1:
        action = 'current'
    elif same:
        action = 'fold: keep the copy that matches, the others are older'
    elif len(held) > 1:
        action = 'bring the new copy and fold the older ones into it'
    elif behind or document == 'README':
        action = 'bring the new copy'
    else:
        action = 'differs, with no newer version there: compare the two by hand'

    row = _row(
        folder,
        document,
        source,
        held,
        held_versions,
        action,
    )

    return row


def _git_output(
    folder: pathlib.Path,
    command: list[str],
) -> str | None:
    """
    What one reading git command prints, or None when git is absent or refuses.
    """
    git_command = [
        'git',
        '--no-optional-locks',
        '-c',
        'core.fsmonitor=false',
        '-C',
        str(folder),
        *command,
    ]

    try:
        completed = subprocess.run(
            git_command,
            capture_output=True,
            check=False,
            encoding='utf-8',
            errors='replace',
        )
    except OSError:

        return None

    output = completed.stdout if completed.returncode == 0 else None

    return output


def _nested_readmes(
    folder: pathlib.Path,
) -> dict[str, pathlib.Path]:
    """
    Each README.md below a project's root, up to three folders down, keyed by its folders' names.
    """
    paths = [
        path
        for pattern
        in NESTED_PATTERNS
        for path
        in sorted(folder.glob(pattern))
    ]
    found = {}

    for path in paths:
        parts = path.relative_to(folder).parts[:-1]
        skipped = any(
            part.startswith('.') or part in SKIPPED_FOLDERS
            for part
            in parts
        )

        if not skipped:
            joined = '_'.join(parts)
            found.setdefault(
                _plain_key(joined),
                path,
            )

    return found


def _nested_row(
    folder: pathlib.Path,
    source: pathlib.Path,
    held: list[pathlib.Path],
) -> dict[str, object]:
    """
    What to do with the copies of one subfolder's README.
    """
    fingerprint = _digest(source)
    same = [
        copy
        for copy
        in held
        if _digest(copy) == fingerprint
    ]
    action = 'current' if same and len(held) == 1 else 'bring the new copy'
    subfolder = source.parent.relative_to(folder).as_posix()
    row = _row(
        folder,
        f'{subfolder}/README',
        source,
        held,
        [None] * len(held),
        action,
    )

    return row


def _plain_key(
    text: str,
) -> str:
    """
    A name in lower case, every run of other characters than letters and digits as `_`.
    """
    underscored = re.sub(
        r'[^a-z0-9]+',
        '_',
        text.lower(),
    )

    return underscored.strip('_')


def _print_report(
    notes_folder: pathlib.Path,
    rows: list[dict[str, object]],
) -> None:
    """
    Each row with its copies and its project's repository, the copies of no project, and the totals.
    """
    repository_lines = {}

    for row in rows:
        folder = pathlib.Path(row['from']).parents[row['document'].count('/')]

        if folder not in repository_lines:
            repository_lines[folder] = git_line(folder)
            print(f'{row["project"]}: {repository_lines[folder]}')

        print(f'{row["project"]} {row["document"]} (there: {row["version_there"]}) — {row["action"]}')

        for name, held_version in zip(
            row['held'],
            row['held_versions'],
            strict=True,
        ):
            suffix = f'  at {held_version}' if held_version else ''
            print(f'    {name}{suffix}')

    matched = {
        name
        for row
        in rows
        for name
        in row['held']
    }
    loose = sorted(
        path.name
        for path
        in notes_folder.iterdir()
        if path.is_file()
        and path.name not in matched
        and LOOSE_COPY.search(path.name)
    )

    for name in loose:
        print(f'no project found for: {name}')

    waiting = sum(
        1
        for row
        in rows
        if row['action'] != 'current'
    )
    summary = '; '.join([
        f'{len(rows)} documents followed',
        f'{waiting} need something',
        f'{len(loose)} copies match no project under the roots given',
    ])
    print(summary)


def _project_rows(
    project_key: str,
    folder: pathlib.Path,
    files: list[pathlib.Path],
) -> list[dict[str, object]]:
    """
    The rows of one project; a document the home holds no copy of is the owner's to add.
    """
    rows = []

    for document in DOCUMENTS:
        escaped = re.escape(project_key)
        wanted = re.compile(rf'(^|_){escaped}_{document.lower()}(_|$)')
        held = [
            path
            for path
            in files
            if wanted.search(_plain_key(path.stem))
        ]

        if held and (folder / f'{document}.md').is_file():
            rows.append(_document_row(
                folder,
                document,
                held,
            ))

    for subfolder_key, source in _nested_readmes(folder).items():
        escaped_names = re.escape(f'{project_key}_{subfolder_key}')
        nested_wanted = re.compile(rf'(^|_){escaped_names}_readme$')
        nested_held = [
            path
            for path
            in files
            if nested_wanted.search(_plain_key(path.stem))
        ]

        if nested_held:
            rows.append(_nested_row(
                folder,
                source,
                nested_held,
            ))

    return rows


def _row(
    folder: pathlib.Path,
    document: str,
    source: pathlib.Path,
    held: list[pathlib.Path],
    held_versions: list[str | None],
    action: str,
) -> dict[str, object]:
    """
    One row of the result.
    """
    names = [
        copy.name
        for copy
        in held
    ]
    row = {
        'project': folder.resolve().name,
        'document': document,
        'version_there': version_of(folder / 'CHANGELOG.md'),
        'from': source.as_posix(),
        'held': names,
        'held_versions': held_versions,
        'action': action,
    }

    return row


def _subfolders(
    root: pathlib.Path,
) -> list[pathlib.Path]:
    """
    A root's folders, hidden ones aside, in name order.
    """
    folders = sorted(
        path
        for path
        in root.iterdir()
        if path.is_dir()
        and not path.name.startswith('.')
    )

    return folders


def _version_key(
    version: str | None,
) -> tuple[int, ...]:
    """
    A version as numbers that sort, empty for none.
    """
    parts = version.split('.') if version else []
    numbers = tuple(
        int(part)
        for part
        in parts
    )

    return (numbers)


if __name__ == '__main__':
    sys.exit(main())
