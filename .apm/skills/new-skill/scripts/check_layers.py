"""
Every piece of a home says who it is for, and no shared piece names a private one.

    uv run --no-project python -I check_layers.py HOME

It only reads. In HOME's `.apm/`:

- each skill, command, agent, instruction, hook and server has a layer: `base`, `investing` or
  `own`, as `layer: x` in its frontmatter (under `metadata`) or as a comment line `# layer: x`; a
  server, a `.py` file, says it in a comment among its first lines;
- a home whose `.apm/` holds nothing but the researcher's own agent and skill, named by `name:` in
  the home's `apm.yml` or by `**Name:**` in RESEARCHER.md, has both taken as `own` when they say no
  layer;
- a skill's or an agent's `name:` is also its file's, and a shared piece is named in AGENTS.md;
- no shared piece, in any of its files, names an `own` piece, the owner, the researcher, a project of
  the table under `## The strategies and projects it works on` in RESEARCHER.md, or a name under
  `private_names:` in settings.yml. A project under `public_names:` there may be named. A name of
  fewer than three characters is not looked for.

A name found is reported by its file and line and by where it is listed; a private name is never
printed, `[private]` standing where one would show.

Exit codes: 0 nothing found · 1 something to fix, or HOME holds no `.apm/`.
It needs only the standard library, and writes nothing.
"""
import dataclasses
import pathlib
import re
import sys
import unicodedata

__all__ = [
    'main',
]

LAYERS = (
    'base',
    'investing',
    'own',
)
LAYER_LINE = re.compile(
    r'^\s*(?:#\s*)?layer:\s*([a-z]+)\s*$',
    re.MULTILINE,
)
MINIMUM_NAME_LENGTH = 3
PROJECTS_HEADING = re.compile(
    r'^## The strategies and projects it works on[ \t]*$',
    re.MULTILINE,
)
SERVER_HEAD_LINES = 30
SERVER_LAYER_LINE = re.compile(
    r'^\s*#\s*layer:\s*([a-z]+)\s*$',
    re.MULTILINE,
)


@dataclasses.dataclass(frozen=True)
class Piece:
    """
    One piece of the home: what it is, its name, the file that says its layer, and all its files.
    """
    files: list[pathlib.Path]
    kind: str
    name: str
    path: pathlib.Path


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Check the home named on the command line and print what there is to fix.
    """
    _configure_console()
    given = sys.argv[1:] if arguments is None else arguments

    home = pathlib.Path(given[0] if given else '.')

    if len(given) != 1 or not (home / '.apm').is_dir():
        print(__doc__, file=sys.stderr)

        return 1

    pieces = _pieces(home)
    layers = _layers(
        home,
        pieces,
    )
    names = _private_names(home)

    for piece in pieces:
        if layers[piece.path] == 'own' and len(piece.name) >= MINIMUM_NAME_LENGTH:
            known = {
                name.casefold()
                for name
                in names
            }

            if piece.name.casefold() not in known:
                names[piece.name] = 'a piece marked own'

    patterns = {
        re.compile(
            rf'(?<![^\W_]){re.escape(name)}(?![^\W_])',
            re.IGNORECASE,
        ): where
        for name, where
        in names.items()
    }
    faults = _faults(
        home,
        pieces,
        layers,
        patterns,
    )

    for fault in faults:
        print(_masked(
            fault,
            patterns,
        ))

    said = list(layers.values())
    counts = ', '.join(
        f'{said.count(layer)} {layer}'
        for layer
        in LAYERS
    )
    piece_count = len(pieces)
    print(f'{piece_count} pieces: {counts}; {len(faults)} to fix')
    exit_code = 1 if faults else 0

    return exit_code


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


def _faults(
    home: pathlib.Path,
    pieces: list[Piece],
    layers: dict[pathlib.Path, str | None],
    patterns: dict[re.Pattern[str], str],
) -> list[str]:
    """
    What there is to fix, one line each, in the order of the pieces.
    """
    rules = _read(home / 'AGENTS.md')
    faults = []

    for piece in pieces:
        shown = piece.path.relative_to(home).as_posix()
        layer = layers[piece.path]
        called = re.search(
            r'^name:\s*(\S+)',
            _read(piece.path),
            re.MULTILINE,
        ) if piece.kind in ('skill', 'agent') else None

        if called and called.group(1) != piece.name:
            faults.append(f'{shown}: it calls itself `{called.group(1)}`, not `{piece.name}`')

        if layer not in LAYERS:
            faults.append(f'{shown}: the {piece.kind} `{piece.name}` says no layer: base, investing or own')
            continue

        if layer == 'own':
            continue

        if piece.kind != 'instruction' and f'`{piece.name}`' not in rules:
            faults.append(f'AGENTS.md: the {layer} {piece.kind} `{piece.name}` is not named there')

        faults.extend(_named_lines(
            home,
            piece,
            layer,
            patterns,
        ))

    return faults


def _layer_of(
    piece: Piece,
) -> str | None:
    """
    The layer a piece says, or None: from its frontmatter, else from its first lines.
    """
    text = _read(piece.path)

    if piece.path.suffix == '.py':
        head = '\n'.join(text.splitlines()[:SERVER_HEAD_LINES])
        found = SERVER_LAYER_LINE.search(head)
    else:
        head = text.split('\n---', 1)[0] if text.startswith('---') else text[:1500]
        found = LAYER_LINE.search(head)

    layer = found.group(1) if found else None

    return layer


def _layers(
    home: pathlib.Path,
    pieces: list[Piece],
) -> dict[pathlib.Path, str | None]:
    """
    Each piece's layer, the researcher's own agent and skill taken as `own` in a home that holds
    nothing else.
    """
    own_names = _researcher_names(home)
    only_the_researcher = all(
        piece.kind in ('agent', 'skill') and piece.name.casefold() in own_names
        for piece
        in pieces
    )
    said = {
        piece.path: _layer_of(piece)
        for piece
        in pieces
    }
    layers = {
        path: 'own' if only_the_researcher and layer is None else layer
        for path, layer
        in said.items()
    }

    return layers


def _listed_under(
    key: str,
    text: str,
) -> list[str]:
    """
    The items of a block list of settings.yml.
    """
    block = re.search(
        rf'^{key}:\s*(.*(?:\n[ \t]+-.*)*)',
        text,
        re.MULTILINE,
    )
    items = re.findall(
        r'-\s*[\'"]?([^\'"\n#]+)',
        block.group(1),
    ) if block else []
    names = [
        item.strip()
        for item
        in items
    ]

    return names


def _masked(
    line: str,
    patterns: dict[re.Pattern[str], str],
) -> str:
    """
    A report line with every private name in it covered, a path or a piece's name included.
    """
    covered = [line]

    for pattern in patterns:
        covered.append(pattern.sub('[private]', covered[-1]))

    return covered[-1]


def _named_lines(
    home: pathlib.Path,
    piece: Piece,
    layer: str,
    patterns: dict[re.Pattern[str], str],
) -> list[str]:
    """
    The lines of a shared piece's files that name something private.
    """
    faults = []
    files = [
        file
        for file
        in piece.files
        if '__pycache__' not in file.parts
    ]

    for file in files:
        shown = file.relative_to(home).as_posix()

        file_lines = _read(file).splitlines()

        for number, line in enumerate(file_lines, 1):
            listings = sorted({
                where
                for pattern, where
                in patterns.items()
                if pattern.search(line)
            })
            faults.extend(
                f'{shown}:{number}: a {layer} piece names something private ({where})'
                for where
                in listings
            )

    return faults


def _pieces(
    home: pathlib.Path,
) -> list[Piece]:
    """
    Every skill, agent, command, instruction, hook and server of the home's `.apm/`.
    """
    root = home / '.apm'
    skills = [
        Piece(
            files=sorted(
                path
                for path
                in folder.rglob('*')
                if path.is_file()
            ),
            kind='skill',
            name=folder.name,
            path=folder / 'SKILL.md',
        )
        for folder
        in sorted((root / 'skills').glob('*'))
        if (folder / 'SKILL.md').is_file()
    ]
    single_files = [
        (
            'agent',
            'agents',
            '.agent.md',
        ),
        (
            'command',
            'prompts',
            '.prompt.md',
        ),
        (
            'instruction',
            'instructions',
            '.instructions.md',
        ),
    ]
    documents = [
        Piece(
            files=[path],
            kind=kind,
            name=path.name.removesuffix(suffix),
            path=path,
        )
        for kind, folder, suffix
        in single_files
        for path
        in sorted((root / folder).glob(f'*{suffix}'))
    ]
    hooks = [
        Piece(
            files=[path],
            kind='hook',
            name=path.stem,
            path=path,
        )
        for path
        in sorted((root / 'hooks').rglob('*'))
        if path.is_file() and '__pycache__' not in path.parts
    ]
    servers = [
        Piece(
            files=[path],
            kind='server',
            name=path.stem.replace('_', '-'),
            path=path,
        )
        for path
        in sorted((root / 'mcp').glob('*.py'))
    ]
    pieces = skills + documents + hooks + servers

    return pieces


def _private_names(
    home: pathlib.Path,
) -> dict[str, str]:
    """
    Each private name of RESEARCHER.md and settings.yml, with where it is listed.
    """
    choices = _read(home / 'settings.yml')
    text = _read(home / 'RESEARCHER.md')
    public = {
        name.casefold()
        for name
        in _listed_under(
            'public_names',
            choices,
        )
    }
    listed = []
    owner = re.search(
        r'\*\*Works for:\*\*[ \t]*([^,\n]+)',
        text,
    )

    if owner and not owner.group(1).startswith('<'):
        whole = owner.group(1).strip()
        first = whole.split()[0] if whole else ''
        listed.append((whole, "the owner's name, in RESEARCHER.md"))
        listed.append((first, "the owner's name, in RESEARCHER.md"))

    called = _researcher_name(text)
    listed.append((called, "the researcher's name, in RESEARCHER.md"))
    listed.extend(
        (project, 'a project, in RESEARCHER.md')
        for project
        in _projects(text)
        if project.casefold() not in public
    )
    listed.extend(
        (name, 'private_names, in settings.yml')
        for name
        in _listed_under(
            'private_names',
            choices,
        )
    )
    names = {
        name: where
        for name, where
        in listed
        if len(name) >= MINIMUM_NAME_LENGTH
    }

    return names


def _projects(
    text: str,
) -> list[str]:
    """
    The names in the first column of the projects table; none when its heading is absent. The
    table's header, its rule and the template's placeholder rows are not projects.
    """
    heading = PROJECTS_HEADING.search(text)

    if heading is None:

        return []

    section = text[heading.end():].split('\n## ', 1)[0]
    cells = re.findall(
        r'^\|[ \t]*([^|\n]+?)[ \t]*\|',
        section,
        re.MULTILINE,
    )
    names = [
        re.split(r'\s+—\s+', cell)[0].strip()
        for cell
        in cells
    ]
    projects = [
        name
        for name
        in names
        if name
        and not set(name) <= set('-: ')
        and name != 'Strategy or project'
        and not name.startswith(('<', '*'))
    ]

    return projects


def _read(
    path: pathlib.Path,
) -> str:
    """
    A file's text as UTF-8, any byte order mark dropped; empty when it is not there.
    """
    if not path.is_file():

        return ''

    text = path.read_text(
        encoding='utf-8-sig',
        errors='replace',
    )

    return text


def _researcher_name(
    text: str,
) -> str:
    """
    The researcher's name in RESEARCHER.md, empty while it is the template's placeholder.
    """
    called = re.search(
        r'\*\*Name:\*\*[ \t]*(\S+)',
        text,
    )
    name = called.group(1) if called else ''
    given = '' if name.startswith('<') else name

    return given


def _researcher_names(
    home: pathlib.Path,
) -> set[str]:
    """
    The names the researcher's own agent and skill may have: apm.yml's `name:`, and the name in
    RESEARCHER.md as written and as a slug, accents dropped.
    """
    package = re.search(
        r'^name:[ \t]*[\'"]?([^\'"\s#]+)',
        _read(home / 'apm.yml'),
        re.MULTILINE,
    )
    called = _researcher_name(_read(home / 'RESEARCHER.md'))
    decomposed = unicodedata.normalize(
        'NFKD',
        called,
    )
    ascii_bytes = decomposed.encode(
        'ascii',
        'ignore',
    )
    plain = ascii_bytes.decode('ascii')
    slug = re.sub(
        r'[^a-z0-9]+',
        '-',
        plain.casefold(),
    )
    names = {
        called.casefold(),
        package.group(1).casefold() if package else '',
        slug.strip('-'),
    }
    given = names - {''}

    return given


if __name__ == '__main__':
    sys.exit(main())
