"""
Write, in a researcher's home, what depends on this computer: where the library's server is, and
that git runs the home's security check before it sends.

    uv run --no-project python -I place_home.py HOME                   what it would change
    uv run --no-project python -I place_home.py HOME --write           change it
    uv run --no-project python -I place_home.py HOME --package FOLDER  the package to point to
    uv run --no-project python -I place_home.py HOME --connect         the block for another app

In HOME's `apm.yml`, `dependencies: mcp:` gets exactly one entry named `researcher-library`, which
runs the package's `researcher_library.py` on this home by absolute paths; every other line and
entry stays as it is. When no assistant on this computer's list, `~/.apm/apm.yml`, takes a server
from APM, as with Grok Build alone, the entry is left out instead, since an install that declares
one then fails; the skills read the library's files. In HOME's local git settings, `core.hooksPath` becomes `.githooks`, unless it
already says something else or HOME has hooks of its own in `.git/hooks`.

Without `--package` it takes the first package installed for the user under `~/.apm/apm_modules/`,
else the one this script sits in, and always says which.

With `--connect` it writes nothing: it prints the same server as the JSON most apps take, under
`mcpServers`, for the owner to paste in another app's settings. Standard output holds only the block.

Exit codes: 0 done, or nothing to change · 1 it refuses, the reason printed · 2 usage.
It needs only the standard library, and git for the second part.
"""
import argparse
import dataclasses
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import typing

SCRIPT_DIRECTORY = pathlib.Path(__file__).resolve().parent

if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

import user_targets  # noqa: E402  the skill's own folder is on the path only from here

__all__ = [
    'Package',
    'Refusal',
    'Replacement',
    'main',
]

HOOKS_FOLDER = '.githooks'
# Where an install for the user puts the package, the current name first.
INSTALLED_FOLDERS = (
    'KaxaNuk/Researcher',
    'KaxaNuk/KaxaNuk-Researcher',
    '_local/KaxaNuk-Researcher',
    '_local/Researcher',
)
SERVER_NAME = 'researcher-library'
SERVER_NAME_LINE = re.compile(rf'(?:^\s*(?:-\s+)?|[{{,]\s*)name:\s*["\']?{SERVER_NAME}["\']?\s*(?:$|[,}}#])')
# The assistants APM writes a server for, each checked by an install with APM 0.33.0.
SERVER_TARGETS = frozenset({
    'antigravity',
    'claude',
    'codex',
    'copilot',
})
SERVER_SCRIPT = '.apm/skills/query/scripts/researcher_library.py'


@dataclasses.dataclass(frozen=True)
class Package:
    """
    The package to point to, and in words why that one.
    """
    folder: pathlib.Path
    reason: str


class Refusal(Exception):
    """
    Why nothing is changed, in words for the person at the keyboard.
    """


@dataclasses.dataclass(frozen=True)
class Replacement:
    """
    The lines of the manifest to replace, from `start` up to `stop`, and what goes there.
    """
    block: list[str]
    start: int
    stop: int


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Say what this computer's part of a home would change, and change it on `--write`.
    """
    _configure_console()
    parser = _build_parser()
    options = parser.parse_args(arguments)
    absolute = os.path.abspath(options.home)
    home = pathlib.Path(absolute)

    try:
        if options.connect:
            block = _connection(
                home,
                options.package,
            )
            print(block)

            return 0

        changes = _place(
            home,
            options.package,
            options.write,
        )
    except Refusal as refusal:
        print(refusal, file=sys.stderr)

        return 1

    if not changes:
        print('nothing to change')
    elif not options.write:
        print('nothing is written yet: run it again with --write')

    return 0


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the home, the package and whether to write.
    """
    parser = argparse.ArgumentParser(
        prog='place_home.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'home',
        help="the home's folder",
    )
    parser.add_argument(
        '--package',
        help='the KaxaNuk Researcher package to point to',
    )
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        '--connect',
        action='store_true',
        help="print the block that connects another app to this home's library, and write nothing",
    )
    action.add_argument(
        '--write',
        action='store_true',
        help='make the changes',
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


def _connection(
    home: pathlib.Path,
    package_given: str | None,
) -> str:
    """
    The server as the JSON another app's settings take, what is worth knowing said on standard error.
    """
    server = _find_server(
        home,
        package_given,
        sys.stderr,
    )
    command = _uv_command(sys.stderr)
    arguments = _server_arguments(
        home,
        server,
    )
    settings = {
        'mcpServers': {
            SERVER_NAME: {
                'command': command,
                'args': arguments,
            },
        },
    }

    return json.dumps(
        settings,
        ensure_ascii=False,
        indent=2,
    )


def _content_indent(
    line: str,
) -> int | None:
    """
    How far a line with something on it is indented; None for an empty line or a comment.
    """
    bare = line.strip()

    if not bare or bare.startswith('#'):

        return None

    unindented = line.lstrip(' ')

    return len(line) - len(unindented)


def _entry_lines(
    command: str,
    values: list[str],
    indent: int,
) -> list[str]:
    """
    The server's entry, its dash at the given indent.
    """
    pad = ' ' * indent
    arguments = [
        f'{pad}    - {value}'
        for value
        in values
    ]

    return [
        f'{pad}- name: {SERVER_NAME}',
        f'{pad}  registry: false',
        f'{pad}  transport: stdio',
        f'{pad}  command: {command}',
        f'{pad}  args:',
        *arguments,
    ]


def _entry_spans(
    lines: list[str],
    held: list[int],
    indent: int,
) -> list[range]:
    """
    The lines of each entry of a list, one span an entry.
    """
    return [
        range(
            number,
            _indented_past(
                lines,
                number,
                indent,
            ),
        )
        for number
        in held
        if _content_indent(lines[number]) == indent
    ]


def _find_package(
    given: str | None,
) -> Package:
    """
    The package to point to: the one given, else the first installed, else this script's own.
    """
    if given:
        absolute = os.path.abspath(given)

        return Package(
            folder=pathlib.Path(absolute),
            reason='given with --package',
        )

    modules = pathlib.Path.home() / '.apm' / 'apm_modules'
    installed = [
        modules / name
        for name
        in INSTALLED_FOLDERS
        if (modules / name).is_dir()
    ]

    if installed:

        return Package(
            folder=installed[0],
            reason='installed for the user',
        )

    script = os.path.abspath(__file__)
    own = pathlib.Path(script).parents[4]

    return Package(
        folder=own,
        reason='the folder this script sits in: none is installed for the user',
    )


def _find_server(
    home: pathlib.Path,
    package_given: str | None,
    stream: typing.TextIO,
) -> pathlib.Path:
    """
    The library's server in the package to point to, once the folder is a home and the server is there.
    """
    for name in ('RESEARCHER.md', 'apm.yml'):
        if not (home / name).is_file():
            message = f'not a home, no {name} in: {home}'

            raise Refusal(message)

    package = _find_package(package_given)
    server = package.folder / SERVER_SCRIPT
    shown = package.folder.as_posix()
    print(
        f'package: {shown} ({package.reason})',
        file=stream,
    )

    if not server.is_file():
        missing = server.as_posix()
        absent = f"the library's server is not there: {missing}. Install or update the package first."

        raise Refusal(absent)

    temporary = pathlib.Path(tempfile.gettempdir())
    cleared = temporary.resolve()

    if package.folder.resolve().is_relative_to(cleared):
        print(
            'note: that package is in a temporary folder, which the computer may clear',
            file=stream,
        )

    return server


def _git(
    home: pathlib.Path,
    arguments: list[str],
) -> str | None:
    """
    What git says in the home, or None when it fails or is not installed.
    """
    command = [
        'git',
        '-C',
        str(home),
        *arguments,
    ]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
        )
    except OSError:

        return None

    if completed.returncode != 0:

        return None

    return completed.stdout.strip()


def _indented_past(
    lines: list[str],
    start: int,
    indent: int,
) -> int:
    """
    The line after the last one that belongs to the block opened at `start`: the last with content
    indented past `indent`. Comments and empty lines after it stay outside.
    """
    last = [start]

    for number in range(start + 1, len(lines)):
        depth = _content_indent(lines[number])

        if depth is None:
            continue

        if depth <= indent:
            break

        last.append(number)

    return last[-1] + 1


def _is_top_level(
    home: pathlib.Path,
) -> bool:
    """
    Whether the home is the top folder of a git repository.
    """
    top = _git(
        home,
        [
            'rev-parse',
            '--show-toplevel',
        ],
    )

    if not top:

        return False

    return os.path.samefile(top, home)


def _leave_server_out(
    manifest: pathlib.Path,
    text: str,
    write: bool,
) -> list[str]:
    """
    Take our entry, when there is one, out of the home's apm.yml, every other line as it was.
    """
    print('apm.yml: no assistant on this computer takes the library server, so the skills read the files')
    lines = text.splitlines(keepends=True)
    keys = [
        number
        for number, line
        in enumerate(lines)
        if re.match(r'\s+mcp:\s*(?:#.*)?$', line)
    ]

    if not keys:

        return []

    key = keys[0]
    held = _list_lines(
        lines,
        key,
        _content_indent(lines[key]),
    )

    if not held:

        return []

    spans = _entry_spans(
        lines,
        held,
        _content_indent(lines[held[0]]),
    )
    ours = [
        span
        for span
        in spans
        if _names_server(lines, span)
    ]

    if not ours:

        return []

    removed = {
        number
        for span
        in ours
        for number
        in span
    }

    if len(ours) == len(spans):
        lines[key] = lines[key].replace(
            'mcp:',
            'mcp: []',
            1,
        )

    kept = [
        line
        for number, line
        in enumerate(lines)
        if number not in removed
    ]
    said = f'apm.yml: the {SERVER_NAME} server is left out'
    print(said)

    if write:
        new_text = ''.join(kept)
        manifest.write_bytes(new_text.encode('utf-8'))

    return [said]


def _list_edit(
    lines: list[str],
    key: int,
    command: str,
    values: list[str],
) -> Replacement:
    """
    The edit of a list written one entry a line: ours replaced where it is, else added at its end.
    """
    key_indent = _content_indent(lines[key])
    held = _list_lines(
        lines,
        key,
        key_indent,
    )
    indent = _content_indent(lines[held[0]]) if held else key_indent + 2
    spans = _entry_spans(
        lines,
        held,
        indent,
    )
    ours = [
        span
        for span
        in spans
        if _names_server(lines, span)
    ]
    entry = _entry_lines(
        command,
        values,
        indent,
    )

    if not ours:
        end = held[-1] + 1 if held else key + 1

        return Replacement(
            block=entry,
            start=end,
            stop=end,
        )

    first = ours[0].start
    stop = ours[-1].stop
    replaced = {
        number
        for span
        in ours
        for number
        in span
    }
    comments = [
        lines[number]
        for number
        in sorted(replaced)
        if lines[number].lstrip().startswith('#')
    ]
    others = [
        lines[number]
        for number
        in range(first, stop)
        if number not in replaced
    ]

    return Replacement(
        block=[
            *comments,
            *entry,
            *others,
        ],
        start=first,
        stop=stop,
    )


def _list_lines(
    lines: list[str],
    key: int,
    key_indent: int,
) -> list[int]:
    """
    The numbers of the lines with something on them that make up the list under `mcp:`.
    """
    held: list[int] = []
    dash_indents: list[int] = []

    for number in range(key + 1, len(lines)):
        depth = _content_indent(lines[number])

        if depth is None:
            continue

        is_dash = lines[number].lstrip(' ').startswith('- ')

        if not dash_indents and is_dash and depth >= key_indent:
            dash_indents.append(depth)

        if not dash_indents or depth < dash_indents[0] or (depth == dash_indents[0] and not is_dash):
            break

        held.append(number)

    return held


def _names_server(
    lines: list[str],
    span: range,
) -> bool:
    """
    Whether one of an entry's lines names it as our server.
    """
    named = [
        number
        for number
        in span
        if SERVER_NAME_LINE.search(lines[number])
    ]

    return bool(named)


def _place(
    home: pathlib.Path,
    package_given: str | None,
    write: bool,
) -> list[str]:
    """
    Both parts, each said as it goes; what changed, or would.
    """
    server = _find_server(
        home,
        package_given,
        sys.stdout,
    )
    server_changes = _place_server(
        home,
        server,
        write,
    )
    hook_changes = _place_hook(
        home,
        write,
    )

    return server_changes + hook_changes


def _place_hook(
    home: pathlib.Path,
    write: bool,
) -> list[str]:
    """
    Turn on the home's own git hooks, and make the check executable where that matters.
    """
    hook = home / HOOKS_FOLDER / 'pre-push'

    if not hook.is_file():

        return []

    if not _is_top_level(home):
        print('git: the home is not a repository of its own yet, so the check before a send is not turned on')

        return []

    current = _git(
        home,
        [
            'config',
            '--get',
            'core.hooksPath',
        ],
    )

    if current and current != HOOKS_FOLDER:
        print(f'git: core.hooksPath is already {current}, left as it is: the check before a send is not turned on')

        return []

    others = [
        path.name
        for path
        in sorted((home / '.git' / 'hooks').glob('*'))
        if path.suffix != '.sample'
    ]

    if not current and others:
        names = ', '.join(others)
        print(f'git: .git/hooks holds {names}, so core.hooksPath is left unset: add the check there by hand')

        return []

    changed: list[str] = []

    if not current:
        changed.append(f'git: core.hooksPath = {HOOKS_FOLDER}')

        if write:
            _git(
                home,
                [
                    'config',
                    '--local',
                    'core.hooksPath',
                    HOOKS_FOLDER,
                ],
            )

    mode = hook.stat().st_mode

    if os.name != 'nt' and not mode & stat.S_IXUSR:
        changed.append(f'{HOOKS_FOLDER}/pre-push: made executable')
        executable = mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH

        if write:
            hook.chmod(executable)

    for line in changed:
        print(line)

    return changed


def _place_server(
    home: pathlib.Path,
    server: pathlib.Path,
    write: bool,
) -> list[str]:
    """
    Put the server's entry in the home's apm.yml, its line endings kept.
    """
    manifest = home / 'apm.yml'
    text = manifest.read_bytes().decode('utf-8')

    if not _takes_server():

        return _leave_server_out(
            manifest,
            text,
            write,
        )

    found = _uv_command(sys.stdout)
    command = found if found == 'uv' else _quoted(found)
    script = server.as_posix()
    served = home.as_posix()
    arguments = _server_arguments(
        home,
        server,
    )
    values = [
        _quoted(value) if value in (script, served) else value
        for value
        in arguments
    ]
    new_text = _with_server(
        text,
        command,
        values,
    )

    if new_text == text:

        return []

    said = f'apm.yml: the {SERVER_NAME} server runs {script} on {served}'
    print(said)

    if write:
        manifest.write_bytes(new_text.encode('utf-8'))

    return [said]


def _quoted(
    value: str,
) -> str:
    """
    A YAML double-quoted text.
    """
    escaped = value.replace('\\', '\\\\')
    closed = escaped.replace('"', '\\"')

    return f'"{closed}"'


def _server_arguments(
    home: pathlib.Path,
    server: pathlib.Path,
) -> list[str]:
    """
    What uv is given to run the server on the home.
    """
    return [
        'run',
        '--no-project',
        'python',
        '-I',
        server.as_posix(),
        home.as_posix(),
    ]


def _server_edit(
    lines: list[str],
    command: str,
    values: list[str],
) -> Replacement:
    """
    Which lines of the manifest to replace, and with what.
    """
    tops = [
        number
        for number, line
        in enumerate(lines)
        if re.match(r'dependencies:\s*(?:#.*)?$', line)
    ]
    new_entry = _entry_lines(
        command,
        values,
        4,
    )

    if not tops:
        written = [
            line
            for line
            in lines
            if line.startswith('dependencies:')
        ]

        if written:
            message = 'apm.yml: `dependencies:` is written on one line; write it as a block and run this again'

            raise Refusal(message)

        end = len(lines) - 1 if lines[-1] == '' else len(lines)

        return Replacement(
            block=[
                'dependencies:',
                '  mcp:',
                *new_entry,
            ],
            start=end,
            stop=end,
        )

    block_end = _indented_past(
        lines,
        tops[0],
        0,
    )
    keys = [
        number
        for number
        in range(tops[0] + 1, block_end)
        if re.match(r'\s+mcp:', lines[number])
    ]

    if not keys:

        return Replacement(
            block=[
                '  mcp:',
                *new_entry,
            ],
            start=block_end,
            stop=block_end,
        )

    key = keys[0]
    inline = re.match(r'(\s+mcp:)[ \t]*(\[[ \t]*\])?([ \t]*#.*)?$', lines[key])

    if inline is None:
        flow_list = 'apm.yml: `mcp:` holds a list on one line; write one entry a line and run this again'

        raise Refusal(flow_list)

    if not inline.group(2):

        return _list_edit(
            lines,
            key,
            command,
            values,
        )

    opened = inline.group(1) + (inline.group(3) or '')
    key_indent = _content_indent(lines[key])
    first_entry = _entry_lines(
        command,
        values,
        key_indent + 2,
    )

    return Replacement(
        block=[
            opened,
            *first_entry,
        ],
        start=key,
        stop=key + 1,
    )


def _takes_server() -> bool:
    """
    Whether an assistant on the user's list takes a server from APM; so it is when no list is read.
    """
    try:
        lines = user_targets.read_lines(pathlib.Path.home() / user_targets.MANIFEST_FILE)
    except (OSError, UnicodeDecodeError):

        return True

    key_indexes = user_targets.list_key_indexes(lines)

    if len(key_indexes) != 1:

        return True

    listing = user_targets.read_listing(
        lines,
        key_indexes[0],
    )

    if listing is None:

        return True

    return not SERVER_TARGETS.isdisjoint(listing.names)


def _uv_command(
    stream: typing.TextIO,
) -> str:
    """
    Where uv is on this computer, or its bare name when it is not found.
    """
    located = shutil.which('uv')

    if located is None:
        print(
            'uv was not found, so the command is written as `uv`: a desktop app may not find it',
            file=stream,
        )

        return 'uv'

    return pathlib.Path(located).as_posix()


def _with_server(
    text: str,
    command: str,
    values: list[str],
) -> str:
    """
    A manifest's text with exactly one server entry of ours under `dependencies: mcp:`.
    """
    mark = '\ufeff' if text.startswith('\ufeff') else ''
    ending = '\r' if '\r\n' in text else ''
    raw = text.removeprefix(mark).split('\n')
    lines = [
        line.removesuffix('\r')
        for line
        in raw
    ]
    edit = _server_edit(
        lines,
        command,
        values,
    )

    if lines[edit.start:edit.stop] == edit.block:

        return text

    added = [
        line + ending
        for line
        in edit.block
    ]
    joined = '\n'.join([
        *raw[:edit.start],
        *added,
        *raw[edit.stop:],
    ])
    closed = joined if joined.endswith('\n') else f'{joined}{ending}\n'

    return mark + closed


if __name__ == '__main__':
    sys.exit(main())
