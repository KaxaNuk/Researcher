"""
researcher-library: a read-only MCP server over a researcher's home.

Standard library only, stdio transport, no network, and it never writes. Any assistant that speaks
the Model Context Protocol gets the same seven tools over the same files:

  search    notes and concept pages that answer words or a full question, with the lines that match
  note      one note or page: frontmatter, headings, and a section's text
  related   what a note or page links to and what links to it, with typed relations
  question  the notes that serve a numbered question in RESEARCHER.md
  work      the topics in Work/, each with its state line
  charter   who the owner is and what is being read for, from RESEARCHER.md
  health    counts, and what is unused, unnamed or without a question

`Studies/`, the older name of the work folder, is read too when it exists. A note marked
`sensitivity: restricted` is never returned, and a line that links to it or names it is left out of
whatever is returned; an `INDEX.md` or `README.md` so marked hides its whole folder. A note marked
`confidential` or `internal` is returned with that mark, so the caller can keep it out of anything
shared.

    uv run --no-project python researcher_library.py "D:/Research/Arya"

Arguments
    home    required: the absolute path of the home, the folder that holds RESEARCHER.md

It reads one JSON-RPC message a line from standard input and writes one reply a line to standard
output until the input ends.

Exit codes: 0 the input ended · 1 usage: no home given, a relative path, or a folder without
RESEARCHER.md.
"""
import dataclasses
import json
import math
import os
import pathlib
import re
import sys
import typing
import unicodedata
import urllib.parse

__all__ = [
    'main',
]

FRONTMATTER = re.compile(
    r'\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)',
    re.DOTALL,
)
# A markdown link whose target may hold spaces, one level of parentheses, or sit in angle brackets.
LINK = re.compile(
    r'\[(?:[^\[\]]|\[[^\[\]]*\])*\]\((<[^>\n]*>|(?:[^()\n]|\([^()\n]*\))+)\)',
)
# A work's state in italics, with a date or a word after it.
OPENING_ITALICS = re.compile(r'^\*+(?P<state>[^*]+)\*+')
# `Question 3` in the languages a note is most often written in; the label belongs in English.
QUESTION_WORD = '|'.join([
    '(?:[Qq]uestions?',
    '[Pp]reguntas?',
    '[Pp]erguntas?',
    '[Qq]uest(?:ão|ões)',
    '[Ff]ragen?',
    '[Dd]omand[ae])',
])
RELATION_KINDS = '|'.join([
    'contradicts',
    'example of',
    'part of',
    'same mechanism, other domain',
    'supersedes',
    'supports',
])
RELATION = re.compile(
    rf'^- \*\*({RELATION_KINDS})\*\*:?\s*(.*)$',
    re.MULTILINE,
)
# The names a source is expected to have: authors or organisation, year or ND, title.
SOURCE_NAME = re.compile(
    r'^[A-Z][^_ ]*(?:_(?:de|del|la|las|los|y|e|of|the|and|[A-Z0-9][^_ ]*))*_(?:\d{4}|ND)_',
)

COMBINING_MARK = re.compile(r'[\u0300-\u036f]')
# The words every question holds, in English and Spanish, folded: they say nothing of its subject.
COMMON_WORDS = frozenset({
    'a',
    'about',
    'al',
    'algo',
    'an',
    'and',
    'are',
    'as',
    'at',
    'be',
    'been',
    'but',
    'by',
    'can',
    'como',
    'con',
    'could',
    'cual',
    'cuales',
    'cuando',
    'cuanto',
    'de',
    'del',
    'desde',
    'did',
    'do',
    'does',
    'donde',
    'el',
    'ella',
    'ellos',
    'en',
    'entre',
    'era',
    'es',
    'esa',
    'ese',
    'eso',
    'esta',
    'este',
    'esto',
    'for',
    'from',
    'fue',
    'ha',
    'had',
    'han',
    'has',
    'have',
    'hay',
    'how',
    'i',
    'if',
    'in',
    'into',
    'is',
    'it',
    'its',
    'la',
    'las',
    'le',
    'les',
    'lo',
    'los',
    'mas',
    'may',
    'me',
    'mi',
    'muy',
    'my',
    'ni',
    'no',
    'nos',
    'not',
    'o',
    'of',
    'on',
    'or',
    'our',
    'para',
    'pero',
    'por',
    'porque',
    'puede',
    'que',
    'quien',
    'se',
    'segun',
    'ser',
    'should',
    'si',
    'sin',
    'so',
    'sobre',
    'son',
    'su',
    'sus',
    'te',
    'than',
    'that',
    'the',
    'their',
    'them',
    'then',
    'there',
    'these',
    'they',
    'this',
    'those',
    'tiene',
    'to',
    'tu',
    'un',
    'una',
    'uno',
    'us',
    'was',
    'we',
    'were',
    'what',
    'when',
    'where',
    'which',
    'who',
    'why',
    'will',
    'with',
    'would',
    'y',
    'ya',
    'you',
    'your',
})
# Up to this many words, a query names a thing and a file must hold them all; past it, it is a question.
MOST_WORDS_ALL_NEEDED = 3
# A file that lacks a word is shown only when the words it holds are at least this part of the query.
LEAST_HELD_SHARE = 0.4
QUERY_PUNCTUATION = '.,;:!?¿¡()[]{}"\'«»“”‘’…*`'
# A plural, English or Spanish, is searched without its ending, so either number is found.
PLURAL = re.compile(r'^(\w{3,}[dlnr])es$|^(\w{3,}[^\Ws])s$')

CHARTER_OPTIONAL_SECTION = 'What I am building'
QUESTIONS_SECTION = 'What you are reading for'
CHARTER_SECTIONS = (
    'Who',
    CHARTER_OPTIONAL_SECTION,
    QUESTIONS_SECTION,
)
# File names every folder may hold, which therefore name no note.
GENERIC_STEMS = frozenset({
    'index',
    'log',
    'readme',
})
# A file of these names speaks for its folder.
FOLDER_NOTES = frozenset({
    'INDEX.md',
    'README.md',
})
UNLISTED_NOTES = frozenset({
    'INDEX.md',
    'LOG.md',
})
# Stands where something restricted was, until its line is dropped.
HIDDEN_MARK = '\x00'
KNOWLEDGE_FOLDER = 'Knowledge'
MINIMUM_TERM_LENGTH = 3
WORK_FOLDERS = (
    'Work',
    'Studies',
)

ERROR_INTERNAL = -32603
ERROR_METHOD_NOT_FOUND = -32601
ERROR_PARAMETERS = -32602
ERROR_PARSE = -32700
ERROR_REQUEST = -32600


@dataclasses.dataclass(frozen=True)
class HomeFile:
    """
    One markdown file that may be served: its path, its text with what is restricted left out, and
    its frontmatter.
    """
    meta: dict[str, str]
    path: pathlib.Path
    text: str


@dataclasses.dataclass(frozen=True)
class Restrictions:
    """
    What must never be served: the restricted files, the folders they hide, and the names they are
    known by.
    """
    folders: frozenset[pathlib.Path]
    paths: frozenset[pathlib.Path]
    terms: re.Pattern | None


@dataclasses.dataclass(frozen=True)
class SearchHit:
    """
    A file that holds some of a query's words, which ones, and how well it answers.
    """
    file: HomeFile
    held: list[str]
    score: float


@dataclasses.dataclass(frozen=True)
class Snapshot:
    """
    The home as it is when a tool is called: every file that may be served, and what may not.
    """
    files: list[HomeFile]
    home: pathlib.Path
    restrictions: Restrictions

    @property
    def library(self) -> list[HomeFile]:
        """
        The notes and pages under Knowledge/, without its index and log.
        """
        folder = self.home / KNOWLEDGE_FOLDER
        notes = [
            file
            for file
            in self.files
            if file.path.is_relative_to(folder)
            and file.path.name not in UNLISTED_NOTES
        ]

        return notes


@dataclasses.dataclass(frozen=True)
class Tool:
    """
    One tool: what it does, the function that answers it, and the arguments it takes.
    """
    description: str
    handler: typing.Callable[[Snapshot, dict], dict]
    properties: dict[str, dict]
    required: list[str]


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Check the home named on the command line, then answer standard input until it ends.
    """
    _configure_streams()
    given = sys.argv[1:] if arguments is None else arguments
    problem = _home_problem(given)

    if problem:
        print(problem, file=sys.stderr)

        return 1

    home = pathlib.Path(given[0]).resolve()
    _serve(home)

    return 0


def _card(
    snapshot: Snapshot,
    file: HomeFile,
) -> dict:
    """
    How a file is named in a result: its path, its kind, and its sensitivity when it has one.
    """
    card = {
        'path': _relative_name(snapshot.home, file.path),
        'kind': _kind(file.meta),
    }

    if file.meta.get('sensitivity'):
        card['sensitivity'] = file.meta['sensitivity']

    return card


def _configure_streams() -> None:
    """
    Read and write UTF-8 whatever the console's code page, which `python -I` would otherwise keep.
    """
    sys.stdin.reconfigure(
        encoding='utf-8-sig',
        errors='replace',
    )
    sys.stdout.reconfigure(
        encoding='utf-8',
        errors='replace',
        newline='\n',
    )
    sys.stderr.reconfigure(
        encoding='utf-8',
        errors='replace',
    )


def _error_reply(
    identifier: object,
    code: int,
    message: str,
) -> dict:
    """
    A JSON-RPC error reply.
    """
    reply = {
        'jsonrpc': '2.0',
        'id': identifier,
        'error': {
            'code': code,
            'message': message,
        },
    }

    return reply


def _find_file(
    snapshot: Snapshot,
    name: str,
) -> HomeFile | None:
    """
    The one file meant by a path from the home, or by a file's name, among those that may be served.
    A path that is absolute, climbs with `..` or leads out of Knowledge/ and the work folders is
    refused.
    """
    forward = name.replace('\\', '/')
    pure = pathlib.PurePosixPath(forward)
    windows = pathlib.PureWindowsPath(name)

    if not forward or '..' in pure.parts or pure.is_absolute() or windows.anchor:
        problem = 'give a path from the home, inside Knowledge/ or Work/, without .. or a drive'

        raise ValueError(problem)

    wanted = snapshot.home / pure
    exact = [
        file
        for file
        in snapshot.files
        if file.path == wanted
    ]

    if exact:

        return exact[0]

    # A path that exists but is not served must not fall back to another file of the same name.
    candidates = [] if wanted.exists() else snapshot.files
    hits = [
        file
        for file
        in candidates
        if file.path.name == pure.name
        or file.path.stem == name
    ]
    found = hits[0] if len(hits) == 1 else None

    return found


def _folded(
    text: str,
) -> str:
    """
    A text as it is searched: lower case, and without accents.
    """
    decomposed = unicodedata.normalize(
        'NFD',
        text.casefold(),
    )

    return COMBINING_MARK.sub('', decomposed)


def _front(
    text: str,
) -> dict[str, str]:
    """
    The top-level fields of a file's frontmatter, their quotes stripped.
    """
    match = FRONTMATTER.match(text)

    if match is None:

        return {}

    pairs = [
        line.split(':', 1)
        for line
        in match.group(1).splitlines()
        if ':' in line
        and not line.startswith((' ', '-'))
    ]
    fields = {
        key.strip(): _unquoted(value)
        for key, value
        in pairs
    }

    return fields


def _handle(
    home: pathlib.Path,
    message: object,
) -> dict | None:
    """
    The reply to one JSON-RPC message, or None for a notification.
    """
    envelope = message if isinstance(message, dict) else {}
    method = envelope.get('method')
    identifier = envelope.get('id')

    if not isinstance(method, str):

        return _error_reply(
            identifier,
            ERROR_REQUEST,
            'invalid request',
        )

    if 'id' not in message:

        return None

    parameters = message.get('params') or {}

    if not isinstance(parameters, dict):

        return _error_reply(
            identifier,
            ERROR_PARAMETERS,
            'params must be an object',
        )

    if method == 'initialize':
        result = _initialize_result(parameters)
    elif method == 'ping':
        result = {}
    elif method == 'tools/list':
        result = _list_result()
    elif method == 'tools/call':
        name = parameters.get('name')
        known = _tools()
        tool = known.get(name) if isinstance(name, str) else None
        given = parameters.get('arguments') or {}

        if tool is None or not isinstance(given, dict):
            complaint = 'unknown tool' if tool is None else 'arguments must be an object'

            return _error_reply(
                identifier,
                ERROR_PARAMETERS,
                complaint,
            )

        result = _tool_result(
            home,
            tool,
            given,
        )
    else:

        return _error_reply(
            identifier,
            ERROR_METHOD_NOT_FOUND,
            f'unknown method {method}',
        )

    reply = {
        'jsonrpc': '2.0',
        'id': identifier,
        'result': result,
    }

    return reply


def _held_count(
    line: str,
    words: list[str],
) -> int:
    """
    How many of the words a line holds, however it is cased or accented.
    """
    folded = _folded(line)
    held = [
        word
        for word
        in words
        if word in folded
    ]

    return len(held)


def _held_share(
    hit: SearchHit,
    weights: dict[str, float],
) -> float:
    """
    What part of the query a file holds, each word by its weight.
    """
    held_weight = sum(
        weights[term]
        for term
        in hit.held
    )
    total_weight = sum(weights.values())

    return held_weight / total_weight


def _hidden_names(
    path: pathlib.Path,
    raw: str,
) -> list[str]:
    """
    The names a restricted file is known by: its file's, its title, its first heading and the file
    it is a note on.
    """
    meta = _front(raw)
    heading = re.search(
        r'^#\s+(.+?)\s*$',
        raw,
        re.MULTILINE,
    )
    copy_text = meta.get('local_copy', '').replace('\\', '/')
    copy = pathlib.PurePosixPath(copy_text)
    names = [
        path.stem,
        meta.get('title', ''),
        heading.group(1) if heading else '',
        copy.stem if copy.suffix else '',
    ]

    return names


def _home_problem(
    arguments: list[str],
) -> str:
    """
    What is wrong with the command line, or an empty text when it names a home.
    """
    usage = 'usage: researcher_library.py <absolute path of the home>'

    if len(arguments) != 1:

        return usage

    home = pathlib.Path(arguments[0])

    if not home.is_absolute():

        return f'{usage}\nnot an absolute path: {arguments[0]}'

    if not (home / 'RESEARCHER.md').is_file():

        return f'{usage}\nnot a home, no RESEARCHER.md in: {arguments[0]}'

    return ''


def _initialize_result(
    parameters: dict,
) -> dict:
    """
    The answer to `initialize`: the client's protocol version and what this server offers.
    """
    result = {
        'protocolVersion': parameters.get('protocolVersion', '2024-11-05'),
        'capabilities': {
            'tools': {},
        },
        'serverInfo': {
            'name': 'researcher-library',
            'version': '0.1.0',
        },
    }

    return result


def _is_hidden_name(
    home: pathlib.Path,
    path: pathlib.Path,
) -> bool:
    """
    Whether a path below the home starts, at any depth, with a dot.
    """
    hidden = any(
        part.startswith('.')
        for part
        in path.relative_to(home).parts
    )

    return hidden


def _is_inside(
    path: pathlib.Path,
    roots: list[pathlib.Path],
) -> bool:
    """
    Whether a path, its symbolic links followed, is under one of the roots.
    """
    real = path.resolve()
    inside = any(
        real.is_relative_to(root)
        for root
        in roots
    )

    return inside


def _is_nameable(
    restrictions: Restrictions,
    path: pathlib.Path,
) -> bool:
    """
    Whether a file's or folder's own name holds no restricted name.
    """
    scrubbed = _scrub(
        restrictions,
        path.name,
        path.parent,
    )

    return scrubbed == path.name


def _is_restricted(
    raw: str,
) -> bool:
    """
    Whether a file's frontmatter marks it restricted, however the word is cased or commented.
    """
    value = _front(raw).get('sensitivity', '')
    word = value.split('#', 1)[0]
    bare = word.strip().strip('"\'')
    restricted = bare.casefold() == 'restricted'

    return restricted


def _is_topic(
    snapshot: Snapshot,
    entry: pathlib.Path,
) -> bool:
    """
    Whether an entry of a work folder is a topic that may be named.
    """
    if entry.name.startswith('.') or entry.name == 'Briefs':

        return False

    if not _is_inside(entry, [entry.parent.resolve()]):

        return False

    if entry.is_dir():
        nameable = _is_nameable(
            snapshot.restrictions,
            entry,
        )

        return nameable and entry not in snapshot.restrictions.folders

    served = any(
        file.path == entry
        for file
        in snapshot.files
    )

    return served and entry.name not in UNLISTED_NOTES | FOLDER_NOTES


def _is_under(
    path: pathlib.Path,
    folders: typing.Iterable[pathlib.Path],
) -> bool:
    """
    Whether a path is in one of the folders, as written.
    """
    under = [
        folder
        for folder
        in folders
        if path.is_relative_to(folder)
    ]

    return bool(under)


def _kind(
    meta: dict[str, str],
) -> str:
    """
    A file's kind: its `type`, else a note when it names a local copy.
    """
    fallback = 'note' if 'local_copy' in meta else 'other'
    kind = meta.get('type') or fallback

    return kind


def _link_target(
    folder: pathlib.Path,
    target: str,
) -> pathlib.Path:
    """
    The file a link's target points at, from the folder of the file that holds the link.
    """
    bare = target.strip()
    titled = re.sub(
        r'\s+"[^"]*"$',
        '',
        bare,
    )
    unbracketed = titled.strip('<>')
    without_anchor = unbracketed.split('#', 1)[0]
    decoded = urllib.parse.unquote(without_anchor)
    joined = os.path.normpath(folder / decoded)

    return pathlib.Path(joined)


def _list_result() -> dict:
    """
    The answer to `tools/list`.
    """
    listed = [
        {
            'name': name,
            'description': tool.description,
            'inputSchema': {
                'type': 'object',
                'properties': tool.properties,
                'required': tool.required,
            },
        }
        for name, tool
        in _tools().items()
    ]

    return {'tools': listed}


def _markdown_files(
    home: pathlib.Path,
) -> list[pathlib.Path]:
    """
    Every markdown file under Knowledge/ and the work folders that is not hidden and does not lead,
    through a symbolic link, out of them.
    """
    folders = [
        home / name
        for name
        in (KNOWLEDGE_FOLDER, *WORK_FOLDERS)
        if (home / name).is_dir()
    ]
    roots = [
        folder.resolve()
        for folder
        in folders
    ]
    found = [
        path
        for folder
        in folders
        for path
        in sorted(folder.rglob('*.md'))
        if path.is_file()
        and not _is_hidden_name(home, path)
        and _is_inside(path, roots)
    ]

    return found


def _read(
    path: pathlib.Path,
) -> str:
    """
    A file's text, a byte order mark dropped, in one Unicode form.
    """
    text = path.read_text(
        encoding='utf-8-sig',
        errors='replace',
    )
    composed = unicodedata.normalize(
        'NFC',
        text,
    )

    return composed


def _relative_name(
    home: pathlib.Path,
    path: pathlib.Path,
) -> str:
    """
    A path from the home, with forward slashes.
    """
    return path.relative_to(home).as_posix()


def _restrictions(
    home: pathlib.Path,
    texts: dict[pathlib.Path, str],
) -> Restrictions:
    """
    Which of the files are restricted, which folders that hides, and the pattern of their names.
    """
    marked = [
        path
        for path, raw
        in texts.items()
        if _is_restricted(raw)
    ]
    tops = {
        home / name
        for name
        in (KNOWLEDGE_FOLDER, *WORK_FOLDERS)
    }
    folders = frozenset(
        path.parent
        for path
        in marked
        if path.name in FOLDER_NOTES
        and path.parent not in tops
    )
    paths = frozenset(
        path
        for path
        in texts
        if path in marked
        or _is_under(path, folders)
    )
    visible_names = {
        path.stem.casefold()
        for path
        in texts
        if path not in paths
    }
    names = [
        name
        for path
        in sorted(paths)
        for name
        in _hidden_names(path, texts[path])
    ]
    folder_names = [
        folder.name
        for folder
        in sorted(folders)
    ]
    terms = {
        unicodedata.normalize('NFC', name)
        for name
        in names + folder_names
        if len(name) >= MINIMUM_TERM_LENGTH
        and name.casefold() not in GENERIC_STEMS
        and name.casefold() not in visible_names
    }
    restrictions = Restrictions(
        folders=folders,
        paths=paths,
        terms=_terms_pattern(terms),
    )

    return restrictions


def _safe_reply(
    home: pathlib.Path,
    message: object,
) -> dict | None:
    """
    The reply to a message, or an internal error when answering it fails.
    """
    try:
        reply = _handle(
            home,
            message,
        )
    except Exception as error:
        problem = f'internal error: {type(error).__name__}'
        reply = _error_reply(
            None,
            ERROR_INTERNAL,
            problem,
        )

    return reply


def _scrub(
    restrictions: Restrictions,
    text: str,
    folder: pathlib.Path,
) -> str:
    """
    A text without the lines that link to a restricted file or name one.
    """
    if not restrictions.paths:

        return text

    unlinked = LINK.sub(
        lambda match: (
            HIDDEN_MARK
            if _link_target(folder, match.group(1)) in restrictions.paths
            else match.group(0)
        ),
        text,
    )
    pattern = restrictions.terms
    unnamed = pattern.sub(HIDDEN_MARK, unlinked) if pattern else unlinked
    kept = [
        line
        for line
        in unnamed.split('\n')
        if HIDDEN_MARK not in line
        and not (pattern and pattern.search(urllib.parse.unquote(line)))
    ]

    return '\n'.join(kept)


def _search_card(
    snapshot: Snapshot,
    hit: SearchHit,
    terms: list[str],
) -> dict:
    """
    A search result: the file's card, the lines that hold most of the words, and the words it lacks.
    """
    counted = [
        (_held_count(line, hit.held), line.strip()[:240])
        for line
        in hit.file.text.splitlines()
        if not line.startswith(('---', '  - '))
    ]
    holding = [
        pair
        for pair
        in counted
        if pair[0]
    ]
    best = sorted(
        holding,
        key=lambda pair: -pair[0],
    )
    card = _card(
        snapshot,
        hit.file,
    )
    card['lines'] = [
        line
        for _, line
        in best[:3]
    ]
    lacking = [
        term
        for term
        in terms
        if term not in hit.held
    ]

    if lacking:
        card['without'] = lacking

    return card


def _search_score(
    path: pathlib.Path,
    folded: str,
    weights: dict[str, float],
    average_length: float,
) -> float:
    """
    How well a file answers the words: each counts by how rare it is in the library, its repeats count
    less and less, a long file gets no credit for its length, and a word in the file's name counts more.
    """
    stem = _folded(path.stem)
    relative_length = 0.25 + 0.75 * len(folded) / max(average_length, 1)
    repeats = {
        term: folded.count(term)
        for term
        in weights
    }
    score = sum(
        weight * (repeats[term] / (repeats[term] + 1.2 * relative_length) + (term in stem))
        for term, weight
        in weights.items()
    )

    return score


def _search_terms(
    query: str,
) -> list[str]:
    """
    The words of a query that say what it is about, each once: no accent, no plural, no punctuation
    around it, and none of the words every question holds, unless it holds nothing else.
    """
    stripped = [
        word.strip(QUERY_PUNCTUATION)
        for word
        in _folded(query).split()
    ]
    words = [
        word
        for word
        in stripped
        if word
    ]
    telling = [
        word
        for word
        in words
        if word not in COMMON_WORDS
    ]
    singular = [
        PLURAL.sub(r'\1\2', word)
        for word
        in telling or words
    ]

    return list(dict.fromkeys(singular))


def _section(
    text: str,
    heading: str,
) -> str:
    """
    The text under a heading of the second level or deeper, up to the next second-level heading.
    """
    escaped = re.escape(heading)
    match = re.search(
        rf'^##+ {escaped}\s*\n(.*?)(?=^## |\Z)',
        text,
        re.DOTALL | re.MULTILINE,
    )
    body = match.group(1).strip() if match else ''

    return body


def _serve(
    home: pathlib.Path,
) -> None:
    """
    Answer each line of standard input; no line, however wrong, ends the server.
    """
    for line in sys.stdin:
        stripped = line.strip()

        if not stripped:
            continue

        try:
            message = json.loads(stripped)
        except (RecursionError, ValueError):
            reply = _error_reply(
                None,
                ERROR_PARSE,
                'parse error',
            )
        else:
            reply = _safe_reply(
                home,
                message,
            )

        if reply is not None:
            encoded = json.dumps(reply, ensure_ascii=False)
            sys.stdout.write(f'{encoded}\n')
            sys.stdout.flush()


def _snapshot(
    home: pathlib.Path,
) -> Snapshot:
    """
    Read the home as it is now.
    """
    texts = {
        path: _read(path)
        for path
        in _markdown_files(home)
    }
    restrictions = _restrictions(
        home,
        texts,
    )
    files = [
        _visible_file(
            restrictions,
            path,
            raw,
        )
        for path, raw
        in texts.items()
        if path not in restrictions.paths
    ]
    snapshot = Snapshot(
        files=files,
        home=home,
        restrictions=restrictions,
    )

    return snapshot


def _source_files(
    home: pathlib.Path,
) -> list[pathlib.Path]:
    """
    Every file under Sources/ that is not hidden.
    """
    found = [
        path
        for path
        in sorted((home / 'Sources').rglob('*'))
        if path.is_file()
        and not _is_hidden_name(home, path)
    ]

    return found


def _term_weights(
    terms: list[str],
    folded_texts: dict[pathlib.Path, str],
) -> dict[str, float]:
    """
    How much each word tells: the fewer files hold it, the more; one no file holds tells nothing.
    """
    total = len(folded_texts)
    holders = {
        term: sum(
            term in folded
            for folded
            in folded_texts.values()
        )
        for term
        in terms
    }
    weights = {
        term: math.log(1 + total / (count + 0.5)) if count else 0.0
        for term, count
        in holders.items()
    }

    return weights


def _terms_pattern(
    terms: set[str],
) -> re.Pattern | None:
    """
    One pattern for every restricted name, its spaces and underscores alike, the longest first.
    """
    alternatives = [
        r'[\s_]+'.join(
            re.escape(word)
            for word
            in re.split(r'[\s_]+', term)
        )
        for term
        in sorted(
            terms,
            key=len,
            reverse=True,
        )
    ]

    if not alternatives:

        return None

    joined = '|'.join(alternatives)
    pattern = re.compile(
        rf'(?<![^\W_])(?:{joined})(?![^\W_])',
        re.IGNORECASE,
    )

    return pattern


def _text_argument(
    description: str,
) -> dict:
    """
    The schema of a text argument.
    """
    schema = {
        'type': 'string',
        'description': description,
    }

    return schema


def _tool_charter(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    The charter's sections of RESEARCHER.md, naming those it lacks.
    """
    text = _read(snapshot.home / 'RESEARCHER.md')
    researcher = _scrub(
        snapshot.restrictions,
        text,
        snapshot.home,
    )
    sections = {
        heading: _section(researcher, heading)
        for heading
        in CHARTER_SECTIONS
    }
    charter = {
        heading: body[:4000]
        for heading, body
        in sections.items()
        if body
    }
    missing = [
        heading
        for heading, body
        in sections.items()
        if not body
        and heading != CHARTER_OPTIONAL_SECTION
    ]

    if missing:
        charter['missing'] = missing

    return charter


def _tool_health(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    Counts for the library and what needs attention.
    """
    library = snapshot.library
    notes = [
        file
        for file
        in library
        if _kind(file.meta) == 'note'
    ]
    pages = [
        file
        for file
        in library
        if _kind(file.meta) in ('concept', 'synthesis')
    ]
    work_roots = [
        snapshot.home / name
        for name
        in WORK_FOLDERS
    ]
    cited = {
        _link_target(file.path.parent, target)
        for file
        in snapshot.files
        if _is_under(file.path, work_roots)
        for target
        in LINK.findall(file.text)
    }
    no_question = [
        _relative_name(snapshot.home, file.path)
        for file
        in notes
        if not re.search(
            rf'{QUESTION_WORD}\s+\d',
            _section(file.text, 'Why it is here'),
        )
    ]
    sources = [
        path
        for path
        in _source_files(snapshot.home)
        if _is_nameable(snapshot.restrictions, path)
    ]
    unnamed = [
        _relative_name(snapshot.home, path)
        for path
        in sources
        if not SOURCE_NAME.match(path.stem)
    ]
    cited_count = sum(
        1
        for file
        in notes
        if file.path in cited
    )
    typed_count = sum(
        1
        for file
        in pages
        if RELATION.search(_section(file.text, 'Related'))
    )
    tension_count = sum(
        1
        for file
        in library
        if '[!WARNING]' in file.text
    )
    health = {
        'notes': len(notes),
        'pages': len(pages),
        'sources': len(sources),
        'notes_cited_by_work': cited_count,
        'pages_with_typed_relations': typed_count,
        'files_with_a_tension': tension_count,
        'notes_with_no_question': {
            'count': len(no_question),
            'first': no_question[:20],
        },
        'sources_with_unclear_names': {
            'count': len(unnamed),
            'first': unnamed[:20],
        },
    }

    return health


def _tool_note(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    One note or page: its frontmatter and headings, and its opening or a section's text.
    """
    file = _find_file(
        snapshot,
        str(arguments.get('path', '')),
    )

    if file is None:

        return {'error': 'no single file by that name; give its path from the home'}

    body = FRONTMATTER.sub(
        '',
        file.text,
        count=1,
    )
    headings = re.findall(
        r'^(##+ .+)$',
        body,
        re.MULTILINE,
    )
    note = _card(
        snapshot,
        file,
    )
    note['frontmatter'] = file.meta
    note['headings'] = headings

    if arguments.get('section'):
        limit = int(arguments.get('max_chars', 6000))
        text = _section(
            body,
            str(arguments['section']),
        )
        note['section'] = text[:limit]
    else:
        limit = int(arguments.get('max_chars', 1500))
        note['opening'] = body.strip()[:limit]

    return note


def _tool_question(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    A numbered question of RESEARCHER.md and the notes that say they serve it.
    """
    number = int(arguments.get('number', 0))
    text = _read(snapshot.home / 'RESEARCHER.md')
    researcher = _scrub(
        snapshot.restrictions,
        text,
        snapshot.home,
    )
    reading = _section(
        researcher,
        QUESTIONS_SECTION,
    )
    match = re.search(
        rf'^(?:- \*\*)?{number}\.(?:\*\*)?\s+(.*?)(?=^(?:- \*\*)?\d+\.|^###? |^\*|\Z)',
        reading,
        re.DOTALL | re.MULTILINE,
    )
    serves = re.compile(rf'{QUESTION_WORD}\s+(?:\d+(?:,|\s|and|und|et|e|y|&)+)*\b{number}\b')
    notes = [
        _card(snapshot, file)
        for file
        in snapshot.library
        if serves.search(_section(file.text, 'Why it is here'))
    ]
    words = match.group(1).split() if match else []
    question = ' '.join(words) if match else None
    result = {
        'number': number,
        'question': question,
        'notes': notes,
        'count': len(notes),
    }

    if not reading:
        result['missing'] = f'RESEARCHER.md has no section "{QUESTIONS_SECTION}"'

    return result


def _tool_related(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    What a note or page links to, what links to it, its typed relations and tensions.
    """
    file = _find_file(
        snapshot,
        str(arguments.get('path', '')),
    )

    if file is None:

        return {'error': 'no single file by that name; give its path from the home'}

    served = {
        other.path
        for other
        in snapshot.files
    }
    targets = {
        _link_target(file.path.parent, target)
        for target
        in LINK.findall(file.text)
    }
    outgoing = sorted(
        _relative_name(snapshot.home, path)
        for path
        in targets & served
    )
    incoming = [
        _card(snapshot, other)
        for other
        in snapshot.library
        if other.path != file.path
        and any(
            _link_target(other.path.parent, target) == file.path
            for target
            in LINK.findall(other.text)
        )
    ]
    related = _section(
        file.text,
        'Related',
    )
    typed = [
        {
            'relation': relation,
            'text': text.strip()[:300],
        }
        for relation, text
        in RELATION.findall(related)
    ]
    result = {
        'path': _relative_name(snapshot.home, file.path),
        'typed': typed,
        'tensions_on_it': file.text.count('[!WARNING]'),
        'links_to': outgoing,
        'linked_from': incoming,
    }

    if file.meta.get('sensitivity'):
        result['sensitivity'] = file.meta['sensitivity']

    return result


def _tool_result(
    home: pathlib.Path,
    tool: Tool,
    arguments: dict,
) -> dict:
    """
    A tool's answer as MCP content; a tool's failure is an answer, never a crash.
    """
    try:
        snapshot = _snapshot(home)
        payload = tool.handler(
            snapshot,
            arguments,
        )
        failed = False
    except ValueError as error:
        payload = {'error': str(error)}
        failed = True
    except Exception as error:
        # The message of any other error may carry a path, so only its type is told.
        payload = {'error': type(error).__name__}
        failed = True

    text = json.dumps(
        payload,
        ensure_ascii=False,
        indent=1,
    )
    result = {
        'content': [
            {
                'type': 'text',
                'text': text,
            },
        ],
        'isError': failed,
    }

    return result


def _tool_search(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    The notes and pages that best answer the query, the best first: those holding every word of it,
    and, for a longer question or when none does, those holding its rarer words.
    """
    query = str(arguments.get('query', ''))
    terms = _search_terms(query)
    asked = int(arguments.get('limit', 15))
    limit = max(asked, 0)
    wanted = arguments.get('kind')
    folded_texts = {
        file.path: _folded(file.text)
        for file
        in snapshot.library
        if not wanted or _kind(file.meta) == wanted
    }
    weights = _term_weights(
        terms,
        folded_texts,
    )
    total_length = sum(
        len(folded)
        for folded
        in folded_texts.values()
    )
    average_length = total_length / max(len(folded_texts), 1)
    hits = []

    for file in snapshot.library:
        folded = folded_texts.get(file.path, '')
        held = [
            term
            for term
            in terms
            if term in folded
        ]

        if not held:
            continue

        score = _search_score(
            file.path,
            folded,
            weights,
            average_length,
        )
        hits.append(SearchHit(
            file=file,
            held=held,
            score=score,
        ))

    complete = [
        hit
        for hit
        in hits
        if len(hit.held) == len(terms)
    ]
    is_question = len(terms) > MOST_WORDS_ALL_NEEDED
    partial = [
        hit
        for hit
        in hits
        if len(hit.held) < len(terms)
        and _held_share(hit, weights) >= LEAST_HELD_SHARE
    ]
    candidates = [*complete, *partial] if is_question or not complete else complete
    ranked = sorted(
        candidates,
        key=lambda hit: -hit.score,
    )
    results = [
        _search_card(
            snapshot,
            hit,
            terms,
        )
        for hit
        in ranked[:limit]
    ]

    return {
        'matches': len(complete),
        'results': results,
    }


def _tool_work(
    snapshot: Snapshot,
    arguments: dict,
) -> dict:
    """
    The topics of the work folders, folders and single files, each with its first line.
    """
    entries = [
        entry
        for name
        in WORK_FOLDERS
        if (snapshot.home / name).is_dir()
        for entry
        in sorted((snapshot.home / name).iterdir())
    ]
    topics = [
        _topic(snapshot, entry)
        for entry
        in entries
        if _is_topic(snapshot, entry)
    ]

    return {'topics': topics}


def _tools() -> dict[str, Tool]:
    """
    Every tool by its name, in the order they are listed.
    """
    file_argument = _text_argument('path from the home, or the file\'s name')
    tools = {
        'search': Tool(
            description=' '.join([
                'Find the notes and concept pages that answer a few words or a full question, the best first.',
                'Ask in the language the notes are written in.',
                'Returns paths, kind, matching lines, and under `without` the words a result lacks;',
                '`matches` counts only the files that hold every word.',
            ]),
            handler=_tool_search,
            properties={
                'query': _text_argument('words to look for, or a question'),
                'kind': _text_argument('note, concept or synthesis; omit for all'),
                'limit': {'type': 'integer'},
            },
            required=['query'],
        ),
        'note': Tool(
            description=' '.join([
                'Read one note or page: its frontmatter and headings,',
                'and a section\'s text when `section` names a heading.',
            ]),
            handler=_tool_note,
            properties={
                'path': file_argument,
                'section': _text_argument('a heading\'s text'),
                'max_chars': {'type': 'integer'},
            },
            required=['path'],
        ),
        'related': Tool(
            description='What a note or page links to, what links to it, its typed relations and tensions.',
            handler=_tool_related,
            properties={'path': file_argument},
            required=['path'],
        ),
        'question': Tool(
            description='The notes that say they serve a numbered question under \'What you are reading for\'.',
            handler=_tool_question,
            properties={'number': {'type': 'integer'}},
            required=['number'],
        ),
        'work': Tool(
            description='The topics in Work/, each with its state line.',
            handler=_tool_work,
            properties={},
            required=[],
        ),
        'charter': Tool(
            description='Who the owner is, who the researcher is, what is being built and what is being read for.',
            handler=_tool_charter,
            properties={},
            required=[],
        ),
        'health': Tool(
            description=' '.join([
                'Counts for the library and what needs attention:',
                'notes with no question, unclear source names, tensions, use by Work/.',
            ]),
            handler=_tool_health,
            properties={},
            required=[],
        ),
    }

    return tools


def _topic(
    snapshot: Snapshot,
    entry: pathlib.Path,
) -> dict:
    """
    One topic: its name, the first line of its README.md or of itself, and how many files it holds.
    """
    is_folder = entry.is_dir()
    readme = entry / 'README.md' if is_folder else entry
    texts = [
        file.text
        for file
        in snapshot.files
        if file.path == readme
    ]

    if texts:
        body = FRONTMATTER.sub(
            '',
            texts[0],
            count=1,
        )
        lines = body.strip().splitlines()
        opening = lines[0][:300] if lines else ''
        state = OPENING_ITALICS.sub(r'\g<state>', opening)
    else:
        state = '(no README.md)'

    held = [
        path
        for path
        in (entry.rglob('*') if is_folder else [entry])
        if path.is_file()
        and path not in snapshot.restrictions.paths
    ]
    topic = {
        'topic': entry.name if is_folder else entry.stem,
        'state': state,
        'files': len(held),
    }

    return topic


def _unquoted(
    value: str,
) -> str:
    """
    A frontmatter value without the spaces and quotes around it.
    """
    bare = value.strip()

    return bare.strip('"\'')


def _visible_file(
    restrictions: Restrictions,
    path: pathlib.Path,
    raw: str,
) -> HomeFile:
    """
    A file as it may be served: scrubbed, its sensitivity taken from the file as written.
    """
    text = _scrub(
        restrictions,
        raw,
        path.parent,
    )
    meta = _front(text)
    sensitivity = _front(raw).get('sensitivity')

    if sensitivity:
        meta['sensitivity'] = sensitivity

    return HomeFile(
        meta=meta,
        path=path,
        text=text,
    )


if __name__ == '__main__':
    sys.exit(main())
