"""
Relations between concept pages, write_relations.py: where each line goes, what is already there is
skipped, paths stay inside Knowledge/, and one bad line writes nothing.
"""
import pathlib

import pytest

import write_relations

__all__ = []

DATE = '2026-12-22'
FIRST = 'Finanzas/Señales, momentum.md'
SECOND = 'Física/Calma (y ruido).md'


def make_home(
    tmp_path: pathlib.Path,
    newline: str = '\n',
) -> pathlib.Path:
    """
    A home with two concept pages whose names hold accents, commas, spaces and parentheses.
    """
    home = tmp_path / 'Casa de Sofía, 2'

    for name, title in [(FIRST, 'Señales'), (SECOND, 'Calma')]:
        page = home / 'Knowledge' / name
        page.parent.mkdir(parents=True)
        text = f'---\ntype: concept\nupdated: 2026-01-01\n---\n\n# {title}\n\n## Open\n\n- Una duda.\n'
        ended = text.replace('\n', newline)
        page.write_bytes(ended.encode('utf-8'))

    return home


def run(
    home: pathlib.Path,
    rows: str,
    *flags: str,
) -> int:
    """
    Run the script on a relations file holding the rows.
    """
    relations = home.parent / 'relaciones.tsv'
    relations.write_text(rows, encoding='utf-8')
    exit_code = write_relations.main([
        str(home),
        str(relations),
        '--date',
        DATE,
        *flags,
    ])

    return exit_code


@pytest.mark.parametrize(
    'rows',
    [
        f'{FIRST}\tsupports\t{SECOND}\n',
        f'{FIRST}\tlikes\t{SECOND}\tWhy\n',
        f'{FIRST}\tsupports\t{FIRST}\tWhy\n',
        f'{FIRST}\tsupports\tFinanzas/No.md\tWhy\n',
    ],
)
def test_a_bad_line_writes_nothing(
    tmp_path: pathlib.Path,
    rows: str,
) -> None:
    """
    A line short of a field, with an unknown relation, itself or a missing page exits 1.
    """
    home = make_home(tmp_path)

    assert run(
        home,
        rows,
        '--write',
    ) == 1
    assert '## Related' not in (home / 'Knowledge' / FIRST).read_text(encoding='utf-8')


@pytest.mark.parametrize(
    'other',
    [
        '../secreto.md',
        'Finanzas/../../secreto.md',
        'C:/secreto.md',
        '/secreto.md',
        '..\\secreto.md',
    ],
)
def test_a_path_out_of_knowledge_is_refused(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
    other: str,
) -> None:
    """
    A page outside Knowledge/ stops the run with nothing written.
    """
    home = make_home(tmp_path)
    (home / 'secreto.md').write_text('---\ntype: concept\n---\n', encoding='utf-8')
    before = (home / 'Knowledge' / FIRST).read_bytes()
    rows = f'{FIRST}\tsupports\t{SECOND}\tFine\n{FIRST}\tsupports\t{other}\tNo\n'

    assert run(
        home,
        rows,
        '--write',
    ) == 1
    assert 'is not a path inside Knowledge/' in capsys.readouterr().err
    assert (home / 'Knowledge' / FIRST).read_bytes() == before


def test_a_second_relation_joins_the_section(
    tmp_path: pathlib.Path,
) -> None:
    """
    A later relation is appended to the Related section already there.
    """
    home = make_home(tmp_path)
    run(
        home,
        f'{FIRST}\tsupports\t{SECOND}\tOne\n',
        '--write',
    )
    run(
        home,
        f'{FIRST}\tpart_of\t{SECOND}\tTwo\n',
        '--write',
    )
    text = (home / 'Knowledge' / FIRST).read_text(encoding='utf-8')

    assert text.count('## Related') == 1
    assert text.index('**supports**') < text.index('**part of**')


def test_without_write_nothing_changes(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    The plan counts both pages of a relation that holds both ways, and writes neither.
    """
    home = make_home(tmp_path)
    before = (home / 'Knowledge' / FIRST).read_bytes()

    assert run(home, f'{FIRST}\tcontradicts\t{SECOND}\tDisagree.\n') == 0
    assert '2 lines on 2 pages would be written' in capsys.readouterr().out
    assert (home / 'Knowledge' / FIRST).read_bytes() == before


def test_write_both_ways_with_crlf_and_brackets_once(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    CRLF pages are read, written with LF, linked between angle brackets, and not written twice.
    """
    home = make_home(tmp_path, '\r\n')
    rows = f'{FIRST}\tsame_mechanism\t{SECOND}\tBoth cluster.\r\n'

    assert run(
        home,
        rows,
        '--write',
    ) == 0

    first = (home / 'Knowledge' / FIRST).read_bytes()

    assert b'\r' not in first
    assert f'updated: {DATE}'.encode() in first
    assert '[Calma](<../Física/Calma (y ruido).md>) — Both cluster.' in first.decode('utf-8')
    assert '[Señales](<../Finanzas/Señales, momentum.md>)' in (home / 'Knowledge' / SECOND).read_text(encoding='utf-8')

    capsys.readouterr()

    assert run(
        home,
        rows,
        '--write',
    ) == 0
    assert '0 lines on 0 pages' in capsys.readouterr().out
    assert (home / 'Knowledge' / FIRST).read_bytes() == first
