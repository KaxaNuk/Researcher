"""
The read-only MCP server over a home, researcher_library.py: every tool answers over standard input
and output, nothing restricted is ever served, no path leads out, and no bad line ends it.
"""
import json
import os
import pathlib
import subprocess
import sys

import pytest

import researcher_library

__all__ = []

SCRIPT = pathlib.Path(researcher_library.__file__).resolve()

PAGE = 'Knowledge/Finanzas/Momentum, señales.md'
NOTE = 'Knowledge/Finanzas/Pérez_2021_Señales (v2).md'
SECRET_NOTE = 'Knowledge/Finanzas/Cliente_Zafiro, contrato.md'
SECRET_WORDS = (
    'Zafiro',
    'Contrato Obsidiana',
    'cifra-reservada',
)

RESEARCHER = """# Researcher

## Who

**Name:** Arya

## What you are reading for

1. What does it cost?
2. ¿Persiste el momentum?

*The questions you want answered: the template's help, kept.*

**Find first:** none.
"""

NOTE_TEXT = """---
type: note
local_copy: Sources/Papers/Perez_2021_Senales.pdf
sensitivity: confidential
---
# Señales

## Why it is here

Sirve a las preguntas 1 y 2.

See [the page](<Momentum, señales.md>) 
And [the contract](<Cliente_Zafiro, contrato.md>).
See [encoded](Cliente_Zafiro%2C%20contrato.md).
The Contrato Obsidiana says it pays.
Momentum persists.
"""

PAGE_TEXT = """---
type: concept
---
# Momentum

> [!WARNING] A tension.

## Related

- **supports**: [Pérez](<Pérez_2021_Señales (v2).md>)
- **contradicts**: [Contrato Obsidiana](<Cliente_Zafiro, contrato.md>)
"""

SECRET_TEXT = """---
type: note
local_copy: Sources/Papers/Zafiro.pdf
sensitivity: Restricted
title: Contrato Obsidiana
---
# Contrato Obsidiana

## Why it is here

Question 1: momentum, cifra-reservada. See [the page](<Momentum, señales.md>).
"""


def test_a_bad_line_or_unknown_name_is_an_error_and_the_server_goes_on(
    tmp_path: pathlib.Path,
) -> None:
    """
    Each wrong message gets its JSON-RPC error, and the next one is still answered.
    """
    home = _home(tmp_path)
    replies = _replies(
        home,
        [
            '{not json',
            '[1, 2]',
            _line({'id': 1, 'method': 'no/such'}),
            _line({
                'id': 2,
                'method': 'tools/call',
                'params': {'name': 'no_such'},
            }),
            _line({
                'id': 3,
                'method': 'tools/call',
                'params': [1],
            }),
            _line({
                'id': 4,
                'method': 'tools/call',
                'params': {'name': 'work', 'arguments': [1]},
            }),
            *_calls([('question', {'number': 'one'})]),
            _line({'id': 6, 'method': 'ping'}),
        ],
    )
    codes = [
        reply['error']['code']
        for reply
        in replies[:6]
    ]

    assert codes == [
        -32700,
        -32600,
        -32601,
        -32602,
        -32602,
        -32602,
    ]
    assert replies[6]['result']['isError']
    assert replies[7]['result'] == {}


def test_a_charter_without_its_sections_says_so(
    tmp_path: pathlib.Path,
) -> None:
    """
    A RESEARCHER.md lacking the sections is named as lacking them, never a failure.
    """
    home = _home(tmp_path)
    _write(
        home,
        {'RESEARCHER.md': '# Researcher\n'},
    )
    replies = _replies(
        home,
        _calls([
            ('charter', {}),
            ('question', {'number': 2}),
        ]),
    )

    assert _payload(replies[0]) == {
        'missing': [
            'Who',
            'What you are reading for',
        ],
    }
    assert _payload(replies[1])['question'] is None
    assert 'What you are reading for' in _payload(replies[1])['missing']


@pytest.mark.parametrize(
    'path',
    [
        '../outside.md',
        'Knowledge/../../outside.md',
        'Knowledge\\..\\..\\outside.md',
        '/etc/passwd',
        'C:/Windows/win.ini',
        '\\\\server\\share\\file.md',
    ],
)
def test_a_path_out_of_the_home_is_refused(
    tmp_path: pathlib.Path,
    path: str,
) -> None:
    """
    A path that climbs, is absolute or names a drive is an error, never a file.
    """
    home = _home(tmp_path)
    (tmp_path / 'outside.md').write_text('outside-words', encoding='utf-8')
    replies = _replies(
        home,
        _calls([('note', {'path': path})]),
    )

    assert replies[0]['result']['isError']
    assert 'outside-words' not in json.dumps(replies)


def test_a_question_finds_what_answers_it(
    tmp_path: pathlib.Path,
) -> None:
    """
    A full question finds the note that holds its telling words, without their accents or their number,
    and says which words a result lacks; two words that no file holds together still give the nearest.
    """
    home = _home(tmp_path)
    _write(
        home,
        {
            'Knowledge/Finanzas/Costos_de_operar.md': (
                '---\ntype: concept\n---\n# Costos\n\nLa comisión de cada operación baja el rendimiento.\n'
            ),
        },
    )
    replies = _replies(
        home,
        _calls([
            ('search', {'query': '¿Cuánto bajan las comisiones el rendimiento de una operacion?'}),
            ('search', {'query': 'comisión zafiro'}),
            ('search', {'query': 'de la'}),
        ]),
    )
    question, nearest, common = [
        _payload(reply)
        for reply
        in replies
    ]

    assert question['results'][0]['path'] == 'Knowledge/Finanzas/Costos_de_operar.md'
    assert question['results'][0]['without'] == ['bajan']
    assert nearest['matches'] == 0
    assert _column(
        nearest['results'],
        'without',
    ) == [['zafiro']]
    assert common['matches'] >= 1


def test_a_restricted_readme_hides_its_folder(
    tmp_path: pathlib.Path,
) -> None:
    """
    A topic whose README.md is restricted is not listed, and none of its files is served.
    """
    home = _home(tmp_path)
    _write(
        home,
        {
            'Work/Trato Ámbar/README.md': '---\nsensitivity: restricted\n---\nOpen.\n',
            'Work/Trato Ámbar/memo.md': 'cifra-reservada\n',
        },
    )
    replies = _replies(
        home,
        _calls([
            ('work', {}),
            ('note', {'path': 'Work/Trato Ámbar/memo.md'}),
        ]),
    )
    everything = json.dumps(replies, ensure_ascii=False)

    assert 'Ámbar' not in json.dumps(replies[0], ensure_ascii=False)
    assert 'cifra-reservada' not in everything


def test_a_symbolic_link_out_of_the_home_is_not_served(
    tmp_path: pathlib.Path,
) -> None:
    """
    A link in Knowledge/ to a file outside it is no note of the library.
    """
    home = _home(tmp_path)
    outside = tmp_path / 'outside.md'
    outside.write_text('outside-words', encoding='utf-8')

    try:
        os.symlink(outside, home / 'Knowledge' / 'Leak.md')
    except OSError:
        pytest.skip('symbolic links are not allowed here')

    replies = _replies(
        home,
        _calls([
            ('note', {'path': 'Knowledge/Leak.md'}),
            ('search', {'query': 'outside-words'}),
        ]),
    )

    assert 'error' in _payload(replies[0])
    assert _payload(replies[1])['matches'] == 0


def test_every_tool_answers(
    tmp_path: pathlib.Path,
) -> None:
    """
    The handshake, the list and one call of each of the seven tools.
    """
    home = _home(tmp_path)
    replies = _replies(
        home,
        [
            _line({
                'id': 1,
                'method': 'initialize',
                'params': {'protocolVersion': '2025-06-18'},
            }),
            _line({'method': 'notifications/initialized'}),
            _line({'id': 2, 'method': 'tools/list'}),
            *_calls([
            ('search', {'query': 'MOMENTUM'}),
            ('note', {'path': NOTE, 'section': 'Why it is here'}),
            ('related', {'path': 'Momentum, señales.md'}),
            ('question', {'number': 2}),
            ('work', {}),
            ('charter', {}),
            ('health', {}),
            ]),
        ],
    )
    names = [
        tool['name']
        for tool
        in replies[1]['result']['tools']
    ]
    payloads = [
        _payload(reply)
        for reply
        in replies[2:]
    ]
    search, note, related, question, work, charter, health = payloads

    assert replies[0]['result']['protocolVersion'] == '2025-06-18'
    assert names == [
        'search',
        'note',
        'related',
        'question',
        'work',
        'charter',
        'health',
    ]
    assert search['matches'] == 2
    assert note['sensitivity'] == 'confidential'
    assert 'Sirve a las preguntas 1 y 2.' in note['section']
    assert related['links_to'] == [NOTE]
    assert _column(
        related['linked_from'],
        'path',
    ) == [NOTE]
    assert _column(
        related['typed'],
        'relation',
    ) == ['supports']
    assert related['tensions_on_it'] == 1
    assert question['question'] == '¿Persiste el momentum?'
    assert _column(
        question['notes'],
        'path',
    ) == [NOTE]
    assert _column(
        work['topics'],
        'topic',
    ) == [
        'GPU, cómputo local',
        'Vieja idea',
    ]
    assert work['topics'][0]['state'] == 'Open: waiting for a price. 2026-12-22'
    assert charter['Who'] == '**Name:** Arya'
    assert 'missing' not in charter
    assert health['notes'] == 1
    assert health['pages'] == 1
    assert health['sources'] == 1
    assert health['notes_cited_by_work'] == 1


def test_nothing_restricted_is_served(
    tmp_path: pathlib.Path,
) -> None:
    """
    No tool returns a restricted note, its name, its title or a link to it, and asking for it by
    name reads as asking for a file that is not there.
    """
    home = _home(tmp_path)
    calls = [
        ('search', {'query': 'momentum'}),
        ('search', {'query': 'obsidiana'}),
        ('note', {'path': NOTE, 'max_chars': 6000}),
        ('note', {'path': PAGE, 'max_chars': 6000}),
        ('note', {'path': 'Knowledge/INDEX.md', 'max_chars': 6000}),
        ('related', {'path': PAGE}),
        ('related', {'path': NOTE}),
        ('question', {'number': 2}),
        ('work', {}),
        ('charter', {}),
        ('health', {}),
    ]
    replies = _replies(
        home,
        _calls(calls),
    )
    everything = json.dumps(replies, ensure_ascii=False)

    for word in SECRET_WORDS:
        assert word.casefold() not in everything.casefold()

    assert _payload(replies[1])['matches'] == 0

    asked = _replies(
        home,
        _calls([
            ('note', {'path': SECRET_NOTE}),
            ('related', {'path': 'Cliente_Zafiro, contrato'}),
        ]),
    )

    for reply in asked:
        assert _payload(reply)['error'].startswith('no single file')


@pytest.mark.parametrize(
    'arguments',
    [
        [],
        ['relative/home'],
        ['{empty}'],
    ],
)
def test_without_a_home_it_exits_one(
    tmp_path: pathlib.Path,
    arguments: list[str],
) -> None:
    """
    No argument, a relative path or a folder without RESEARCHER.md: a message and exit 1.
    """
    given = [
        argument.replace('{empty}', str(tmp_path))
        for argument
        in arguments
    ]
    finished = subprocess.run(
        [
            sys.executable,
            '-I',
            str(SCRIPT),
            *given,
        ],
        capture_output=True,
        encoding='utf-8',
        input='',
        timeout=60,
    )

    assert finished.returncode == 1
    assert 'usage:' in finished.stderr
    assert finished.stdout == ''


def _calls(
    asked: list[tuple[str, dict]],
) -> list[str]:
    """
    One tools/call line for each name and its arguments, numbered from 1.
    """
    lines = [
        _line({
            'id': number,
            'method': 'tools/call',
            'params': {'name': name, 'arguments': arguments},
        })
        for number, (name, arguments)
        in enumerate(asked, start=1)
    ]

    return lines


def _column(
    rows: list[dict],
    field: str,
) -> list:
    """
    One field of every row.
    """
    values = [
        row[field]
        for row
        in rows
    ]

    return values


def _home(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A small home with a note, a page, a restricted note, an index and work in both folders.
    """
    home = tmp_path / 'Casa de Arya, prueba'
    index = '\n'.join([
        '# Index',
        '',
        '- [Momentum](<Finanzas/Momentum, señales.md>)',
        '- [Contrato Obsidiana](<Finanzas/Cliente_Zafiro, contrato.md>) — cifra-reservada',
        '',
    ])
    _write(
        home,
        {
            'RESEARCHER.md': RESEARCHER,
            'Knowledge/INDEX.md': index,
            NOTE: NOTE_TEXT,
            PAGE: PAGE_TEXT,
            SECRET_NOTE: SECRET_TEXT,
            'Sources/Papers/Perez_2021_Senales.pdf': '',
            'Sources/Papers/Zafiro.pdf': '',
            'Studies/Vieja idea.md': 'Closed. See [n](<../Knowledge/Finanzas/Pérez_2021_Señales (v2).md>)\n',
            'Work/GPU, cómputo local/README.md': '*Open: waiting for a price.* 2026-12-22\nThe Contrato Obsidiana.\n',
        },
    )

    return home


def _line(
    message: dict,
) -> str:
    """
    One JSON-RPC line.
    """
    versioned = {'jsonrpc': '2.0', **message}

    return json.dumps(versioned, ensure_ascii=False)


def _payload(
    reply: dict,
) -> dict:
    """
    What a tool answered.
    """
    text = reply['result']['content'][0]['text']

    return json.loads(text)


def _replies(
    home: pathlib.Path,
    lines: list[str],
) -> list[dict]:
    """
    Run the server on these lines and return what it wrote.
    """
    sent = ''.join(
        f'{line}\n'
        for line
        in lines
    )
    finished = subprocess.run(
        [
            sys.executable,
            '-I',
            str(SCRIPT),
            str(home),
        ],
        capture_output=True,
        check=True,
        encoding='utf-8',
        input=sent,
        timeout=60,
    )
    replies = [
        json.loads(line)
        for line
        in finished.stdout.splitlines()
    ]

    return replies


def _write(
    home: pathlib.Path,
    files: dict[str, str],
) -> None:
    """
    Write each file of the home.
    """
    for name, text in files.items():
        path = home / name
        path.parent.mkdir(
            exist_ok=True,
            parents=True,
        )
        path.write_text(
            text,
            encoding='utf-8',
            newline='\n',
        )
