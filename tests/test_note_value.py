"""
Tests for note_value.py on a small fake home.
"""
import csv
import pathlib

import pytest

import note_value

__all__ = []

NOTE = '---\nlocal_copy: "{copy}"\n---\n# Note\n\n## Why it is here\n\n{why}\n'
SOURCE = 'Sources/Papers/Muñoz_2020_Riesgo, costo y más.pdf'


@pytest.fixture
def home(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    Three notes: one linked from a page, one from the older Studies/ and Lessons/, one from nowhere.
    """
    folder = tmp_path / 'home, año 1'
    domain = folder / 'Knowledge' / 'Risk'
    _write(
        folder / SOURCE,
        'x',
    )
    _write(
        folder / 'RESEARCHER.md',
        '## What you are reading for\n\n1. Why?\n',
    )
    _write(
        domain / 'kept.md',
        NOTE.format(
            copy=SOURCE,
            why='Pregunta 1.',
        ),
    )
    _write(
        domain / 'studied.md',
        NOTE.format(
            copy='none',
            why='Questions 9.',
        ),
    )
    _write(
        domain / 'alone,é.md',
        NOTE.format(
            copy='Sources/absent.pdf',
            why='Nothing.',
        ),
    )
    _write(
        folder / 'Knowledge' / 'Concepts' / 'idea.md',
        '---\ntype: concept\n---\n[k](../Risk/kept.md)\n',
    )

    for older in (
        'Studies',
        'Lessons',
    ):
        _write(
            folder / older / 'piece.md',
            '[s](../Knowledge/Risk/studied.md)\n',
        )

    return folder


def test_no_charter_takes_no_question_as_dead(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    Without RESEARCHER.md the report still comes, and never calls little use a reason to delete.
    """
    (home / 'RESEARCHER.md').unlink()

    assert note_value.main([
        str(home),
        'Risk',
    ]) == 0

    printed = capsys.readouterr().out

    assert 'no numbered questions' in printed
    assert 'no reason to remove' in printed
    assert 'delete' not in printed.lower()
    assert _verdicts(home)['Risk/studied.md']['dead_questions'] == '-'


def test_scores_and_counts_older_folders(
    home: pathlib.Path,
) -> None:
    """
    Verdicts, links from the older folders, and the source's state.
    """
    rows = _verdicts(home)

    assert rows['Risk/kept.md']['verdict'] == 'keep'
    assert rows['Risk/kept.md']['source_on_disk'] == 'yes'
    assert rows['Risk/kept.md']['source_name_explicit'] == 'yes'
    assert rows['Risk/studied.md']['links'] == 2
    assert rows['Risk/studied.md']['dead_questions'] == '9'
    assert rows['Risk/studied.md']['verdict'] == 'review'
    assert rows['Risk/alone,é.md']['verdict'] == 'candidate'
    assert rows['Risk/alone,é.md']['source_on_disk'] == 'missing'


def test_table_file_and_empty_domain(
    home: pathlib.Path,
    tmp_path: pathlib.Path,
) -> None:
    """
    The CSV holds a row per note; a domain with none writes no file.
    """
    table = tmp_path / 'table, é.csv'
    empty = tmp_path / 'empty.csv'
    note_value.main([
        str(home),
        'Risk',
        '--csv',
        str(table),
    ])

    with table.open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 3
    assert note_value.main([
        str(home),
        'Nothing',
        '--csv',
        str(empty),
    ]) == 0
    assert not empty.exists()
    assert note_value.main([
        str(home / 'absent'),
        'Risk',
    ]) == 1


def _verdicts(
    home: pathlib.Path,
) -> dict[str, dict]:
    """
    The scored rows of the Risk domain by note.
    """
    rows = note_value.score_notes(
        home,
        'Risk',
        note_value.live_questions(home),
    )
    by_note = {
        row['note']: row
        for row
        in rows
    }

    return by_note


def _write(
    path: pathlib.Path,
    text: str,
) -> None:
    """
    Write a file, making its folders.
    """
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    path.write_text(
        text,
        encoding='utf-8',
        newline='\n',
    )
