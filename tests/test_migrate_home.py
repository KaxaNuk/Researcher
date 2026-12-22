"""
Tests of migrate_home.py, the init-researcher skill's script: a home of before 2.0 moves to `Work/`
with every file found and compared, only links changed, and comes back as it was.
"""
import hashlib
import pathlib
import shutil
import subprocess
import unittest.mock

import pytest

import migrate_home

__all__ = []

# A home with accents, commas, spaces and parentheses, two pieces of one name, and links both ways.
FILES = {
    '.gitignore': 'Briefs/\nPortfolio/\n.extracts/\n',
    'Briefs/2026-12-01.md': 'Ver [el estudio](../Studies/Plan,_uno_(b).md).\n',
    'Knowledge/Leyes/Concepto.md': ''.join([
        '---\ntype: concept\n---\n\n# Concepto\n\nVer [el plan](<../../Studies/Plan,_uno_(b).md>), ',
        '[lección](../../Lessons/contratos/progress.md#track) y [web](https://a.b/Studies/x).\n',
    ]),
    'Lessons/contratos/progress.md': '[nota](../../Knowledge/Leyes/Concepto.md)\n',
    'Philosophy/Evolution/2026-11-01.md': '# Ronda 1\n\n[mi vista](../HOW-I-WORK.md)\n',
    'Philosophy/HOW-I-WORK.md': ''.join([
        '# How I work — abogada\n\n## Por qué hago este trabajo\n\n- **Justicia** Mis palabras, tal cual. ',
        '*(round 1)* [nota](../Knowledge/Leyes/Concepto.md)\n',
    ]),
    'Portfolio/RULES.md': 'Reglas, [mi vista](../Philosophy/HOW-I-WORK.md)\n',
    'Projects/Teach/historia/progress.md': 'Lección vieja.\n',
    'RESEARCHER.md': ''.join([
        '# Sofía\n\n## Who\n\n**Name:** Sofía\n\n## Non-negotiables\n\n- Nada de datos de clientes.\n\n',
        '[estudio](Studies/Plan,_uno_(b).md)\n',
    ]),
    'Sources/Papers/Uno_2020_Título.md': '[x](../../Studies/)\n',
    'Studies/.gitkeep': '',
    'Studies/Casa (nueva)/README.md': '*idea, 2026-10-01: la casa*\n\n[otro](../Plan,_uno_(b).md)\n',
    'Studies/Plan,_uno_(b).md': '*active, 2026-10-01: el plan*\r\n\r\n[n](../Knowledge/Leyes/Concepto.md)\r\n',
}


def digests(
    home: pathlib.Path,
) -> dict[str, str]:
    """
    Each file of the home and its digest, git's own folder left aside.
    """
    contents = {
        name: (home / name).read_bytes()
        for name
        in migrate_home._files(home)
    }
    found = {
        name: hashlib.sha256(content).hexdigest()
        for name, content
        in contents.items()
    }

    return found


def git(
    home: pathlib.Path,
    *arguments: str,
) -> str:
    """
    Run git in the home, with a name of the test's own.
    """
    completed = subprocess.run(
        [
            'git',
            '-C',
            str(home),
            '-c',
            'user.name=Prueba',
            '-c',
            'user.email=<>',
            '-c',
            'core.autocrlf=false',
            *arguments,
        ],
        capture_output=True,
        check=True,
        encoding='utf-8',
    )

    return completed.stdout


@pytest.fixture(name='home')
def make_home(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    The home, saved as a version.
    """
    home = tmp_path / 'Casa de Sofía, 2 (ñ)'

    for name, text in FILES.items():
        path = home / name
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_bytes(text.encode('utf-8'))

    git(home, 'init')
    save(home)

    return home


def read(
    home: pathlib.Path,
    name: str,
) -> str:
    """
    A file's text, its line endings as they are.
    """
    text = (home / name).read_bytes().decode('utf-8')

    return text


def save(
    home: pathlib.Path,
) -> None:
    """
    Save everything git does not ignore as a version.
    """
    git(
        home,
        'add',
        '-A',
    )
    git(
        home,
        'commit',
        '-qm',
        'Una versión',
    )


def test_a_failed_move_puts_the_home_back(
    home: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    A file that cannot be moved leaves the home exactly as it was.
    """
    before = digests(home)
    monkeypatch.setattr(
        shutil,
        'move',
        unittest.mock.Mock(side_effect=PermissionError('el archivo está abierto')),
    )

    assert migrate_home.main([str(home), '--write']) == 1
    assert 'el archivo está abierto' in capsys.readouterr().err
    assert digests(home) == before


def test_a_name_taken_is_never_written_over(
    home: pathlib.Path,
) -> None:
    """
    A folder already in Work/ stays, and the one that moves takes another name.
    """
    mine = home / 'Work' / 'contratos_Lessons' / 'progress.md'
    mine.parent.mkdir(parents=True)
    mine.write_bytes(b'Mi archivo.\n')
    save(home)

    assert migrate_home.main([str(home), '--write']) == 0
    assert mine.read_bytes() == b'Mi archivo.\n'
    assert (home / 'Work' / 'contratos_Lessons-mine' / 'progress.md').is_file()
    assert '(../../Work/contratos_Lessons-mine/progress.md#track)' in read(
        home,
        'Knowledge/Leyes/Concepto.md',
    )


def test_the_move_keeps_every_word(
    home: pathlib.Path,
) -> None:
    """
    Each file is in its new place, links lead to the same files, and nothing else changed.
    """
    portfolio = read(home, 'Portfolio/RULES.md')

    assert migrate_home.main([str(home), '--write']) == 0
    assert not (home / 'Studies').exists()
    assert not (home / 'Philosophy').exists()
    assert not (home / 'Projects').exists()
    assert read(home, 'Portfolio/RULES.md') == portfolio
    assert (home / 'Work' / 'historia_Lessons' / 'progress.md').is_file()

    concept = read(home, 'Knowledge/Leyes/Concepto.md')

    assert '[el plan](<../../Work/Plan,_uno_(b).md>)' in concept
    assert 'https://a.b/Studies/x' in concept

    plan = read(home, 'Work/Plan,_uno_(b).md')

    assert plan == FILES['Studies/Plan,_uno_(b).md']

    researcher = read(home, 'RESEARCHER.md')

    assert '### Por qué hago este trabajo' in researcher
    assert '- **Justicia** Mis palabras, tal cual. *(round 1)* [nota](Knowledge/Leyes/Concepto.md)' in researcher
    assert researcher.index('## How I work') < researcher.index('## Non-negotiables')
    assert '[estudio](<Work/Plan,_uno_(b).md>)' in researcher
    assert '[mi vista](HOW-I-WORK.md)' in read(
        home,
        'Work/How_My_View_Changed/2026-11-01.md',
    )
    assert 'Work/Briefs' not in git(home, 'status')
    assert git(home, 'tag').strip() == 'before-2.0'


def test_the_plan_changes_nothing(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    Without --write, the plan names each move and touches no file.
    """
    before = digests(home)

    assert migrate_home.main([str(home)]) == 0
    assert 'Studies/Casa (nueva) -> Work/Casa (nueva)' in capsys.readouterr().out
    assert digests(home) == before


def test_twice_has_nothing_to_do(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    A home already moved is left alone.
    """
    migrate_home.main([str(home), '--write'])
    capsys.readouterr()

    assert migrate_home.main([str(home)]) == 0
    assert 'nothing to move' in capsys.readouterr().out


def test_undo_gives_the_same_home(
    home: pathlib.Path,
) -> None:
    """
    Undone, every file has the digest it had, the ones git ignores included.
    """
    before = digests(home)
    migrate_home.main([str(home), '--write'])
    save(home)

    assert digests(home) != before
    assert migrate_home.main([str(home), '--undo']) == 0
    assert digests(home) == before


def test_undo_keeps_what_was_written_since(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    A file changed after the move is kept beside the old one, and a new one stays and is named.
    """
    migrate_home.main([str(home), '--write'])
    changed = home / 'RESEARCHER.md'
    changed.write_bytes(changed.read_bytes() + b'\nUna regla nueva.\n')
    (home / 'Work' / 'Nuevo.md').write_bytes(b'Nuevo.\n')
    capsys.readouterr()

    assert migrate_home.main([str(home), '--undo']) == 0

    said = capsys.readouterr().out

    assert read(home, 'RESEARCHER.md') == FILES['RESEARCHER.md']
    assert 'Una regla nueva.' in read(home, 'RESEARCHER-after-2.0.md')
    assert (home / 'Work' / 'Nuevo.md').is_file()
    assert 'Work/Nuevo.md' in said


def test_work_not_saved_is_refused(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    With a change not saved there would be no way back, so nothing moves.
    """
    (home / 'RESEARCHER.md').write_bytes(b'Cambiado.\n')

    assert migrate_home.main([str(home), '--write']) == 1
    assert 'not saved yet' in capsys.readouterr().err
    assert (home / 'Studies').is_dir()
