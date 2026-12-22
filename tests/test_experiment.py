"""
Tests of experiment.py, the new-experiment skill's script: it writes an experiment from the blanks,
tags an attempt and moves its outputs aside, keeps the trials, lists the lines that state their
count, and compares two runs.
"""
import pathlib
import subprocess

import pytest

import experiment

__all__ = []

# Blanks that hold each way the real ones name an experiment, so the numbering is tested without them.
FAKE_BLANKS = {
    'blueprint-template.md': '\n'.join([
        '# Blueprint — Experiment N',
        'See [`FINDINGS_N.md`](FINDINGS_N.md) and [`JOURNAL_N.md`](JOURNAL_N.md).',
        'The benchmark `JOURNAL_1.md` chose.',
        '',
    ]),
    'experiment-notebook_marimo.py': '\n'.join([
        '    # Experiment 1 — the first rule against the benchmark',
        '',
        '    Experiment 1 is the **first rule** `JOURNAL_1.md` chose, and the',
        '    yardstick; **its rules freeze once `FINDINGS_1.md` reports**.',
        '',
        '    The hypothesis is in [`BLUEPRINT_1.md`](BLUEPRINT_1.md).',
        '    `uv run python Experiments/Experiment_1/experiment_1_marimo.py`',
        '    ## 1 · The panel',
        '',
    ]),
    'findings-template.md': '# Findings — Experiment N\n[`BLUEPRINT_N.md`](BLUEPRINT_N.md)\n',
    'journal-template.md': '# Journal — Experiment N\nExperiment 1 is the first rule.\nBefore `BLUEPRINT_1.md`.\n',
}
GIT_IDENTITY = {
    'GIT_AUTHOR_EMAIL': 'sofia@example.com',
    'GIT_AUTHOR_NAME': 'Sofía Pérez',
    'GIT_COMMITTER_EMAIL': 'sofia@example.com',
    'GIT_COMMITTER_NAME': 'Sofía Pérez',
}
SUMMARY = '\n'.join([
    'book,CAGR,Sharpe',
    '"rule, per share",0.1,0.81',
    '"rule, flat",0.1,0.70',
    '"control, per share",0.1,',
    '',
])


@pytest.fixture
def fake_blanks(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    The blanks of `FAKE_BLANKS`, in a folder the script is pointed at.
    """
    folder = tmp_path / 'referencias'
    _write_blanks(folder)
    monkeypatch.setattr(
        experiment,
        'BLANKS_FOLDER',
        folder,
    )

    return folder


@pytest.fixture
def repository(
    monkeypatch: pytest.MonkeyPatch,
    strategy: pathlib.Path,
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    The strategy as a saved git repository, with no git settings of this computer's.
    """
    settings = tmp_path / 'gitconfig'
    settings.touch()
    monkeypatch.setenv(
        'GIT_CONFIG_GLOBAL',
        str(settings),
    )
    monkeypatch.setenv(
        'GIT_CONFIG_NOSYSTEM',
        '1',
    )

    for name, value in GIT_IDENTITY.items():
        monkeypatch.setenv(
            name,
            value,
        )

    (strategy / '.gitignore').write_text(
        'Data/Curator/_history/\nExperiments/*/Backtest/*\n!.gitkeep\n',
        encoding='utf-8',
    )
    _git(
        strategy,
        'init',
        '--quiet',
    )
    _git(
        strategy,
        'add',
        '--all',
    )
    _git(
        strategy,
        'commit',
        '--quiet',
        '-m',
        'Start',
    )

    return strategy


@pytest.fixture
def strategy(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A strategy with Experiment 1, on a path with accents and spaces.
    """
    root = tmp_path / 'Estrategia de Sofía, señal (2021)'
    folder = root / 'Experiments' / 'Experiment_1'

    for output in experiment.OUTPUT_FOLDERS:
        (folder / output).mkdir(parents=True)
        (folder / output / '.gitkeep').touch()

    return root


def test_add_appends_after_an_unfinished_last_line(
    strategy: pathlib.Path,
) -> None:
    """
    A changed Sharpe is a new trial, appended under what is there, even with no final newline.
    """
    source = _write_summary(strategy)
    ledger = strategy / 'Experiments' / 'trials.csv'
    kept = 'trial,date,experiment,attempt,book,sharpe,source\n1,2026-01-01,1,first,rule,0.50,old'
    ledger.write_text(
        kept,
        encoding='utf-8',
        newline='\n',
    )
    arguments = [
        'add',
        str(strategy),
        '1',
        '--attempt',
        'first',
        '--from',
        str(source),
        '--row',
        'per share',
        '--write',
    ]

    assert experiment.main(arguments) == 0

    lines = ledger.read_text(encoding='utf-8').splitlines()

    assert lines[1] == '1,2026-01-01,1,first,rule,0.50,old'
    assert lines[2].startswith('2,')
    assert len(lines) == 4


def test_add_does_not_count_a_repeated_book_again_in_a_later_attempt(
    strategy: pathlib.Path,
) -> None:
    """
    A control priced again with the same Sharpe is the same trial, whatever the attempt.
    """
    source = _write_summary(strategy)
    ledger = strategy / 'Experiments' / 'trials.csv'
    counts = []

    for attempt in ('first', 'second'):
        arguments = [
            'add',
            str(strategy),
            '1',
            '--attempt',
            attempt,
            '--from',
            str(source),
            '--row',
            'per share',
            '--write',
        ]
        experiment.main(arguments)
        kept = ledger.read_text(encoding='utf-8')
        counts.append(kept.count('\n'))

    assert counts[0] > 1
    assert counts[1] == counts[0]


def test_add_refuses_a_file_outside_the_strategy(
    strategy: pathlib.Path,
    tmp_path: pathlib.Path,
) -> None:
    """
    A figure is copied only from a file of the strategy.
    """
    outside = tmp_path / 'summary.csv'
    outside.write_text(
        SUMMARY,
        encoding='utf-8',
    )
    arguments = [
        'add',
        str(strategy),
        '1',
        '--attempt',
        'first',
        '--from',
        str(outside),
        '--write',
    ]

    assert experiment.main(arguments) == 1
    assert not (strategy / 'Experiments' / 'trials.csv').exists()


def test_add_then_trials_keeps_each_book_once(
    capsys: pytest.CaptureFixture,
    strategy: pathlib.Path,
) -> None:
    """
    One trial per book, the Sharpe as written; the same run again adds none; `trials` counts them.
    """
    source = _write_summary(strategy)
    arguments = [
        'add',
        str(strategy),
        '1',
        '--attempt',
        'first',
        '--from',
        str(source),
    ]
    ledger = strategy / 'Experiments' / 'trials.csv'

    assert experiment.main(arguments) == 0
    assert not ledger.exists()

    assert experiment.main([*arguments, '--write']) == 0
    written = ledger.read_bytes()

    assert written.count(b'\n') == 3
    assert b'\r' not in written
    assert b',rule,0.81,' in written
    assert b',control,,' in written

    capsys.readouterr()

    assert experiment.main([*arguments, '--write']) == 0
    assert 'kept already' in capsys.readouterr().out
    assert ledger.read_bytes() == written

    assert experiment.main(['trials', str(strategy)]) == 0
    output = capsys.readouterr().out

    assert '2 trials' in output
    assert '1 with no Sharpe' in output
    assert 'Experiment 1, first: 2' in output


def test_attempt_refuses_what_is_not_saved(
    repository: pathlib.Path,
) -> None:
    """
    With something not saved, no tag is made and nothing moves.
    """
    (repository / 'notes.md').write_text(
        'new\n',
        encoding='utf-8',
    )
    arguments = [
        'attempt',
        str(repository),
        '1',
        '--name',
        'recent-high',
        '--write',
    ]

    assert experiment.main(arguments) == 1
    assert _git(repository, 'tag') == ''


def test_attempt_tags_the_saved_version_and_moves_the_outputs(
    repository: pathlib.Path,
) -> None:
    """
    A dry run changes nothing; with `--write` the version is tagged and the outputs moved, not deleted.
    """
    folder = repository / 'Experiments' / 'Experiment_1'
    output = folder / 'Backtest' / 'señal.csv'
    output.write_text(
        'a,b\n',
        encoding='utf-8',
    )
    arguments = [
        'attempt',
        str(repository),
        '1',
        '--name',
        'recent-high',
    ]

    assert experiment.main(arguments) == 0
    assert output.exists()
    assert _git(repository, 'tag') == ''

    assert experiment.main([*arguments, '--write']) == 0

    moved = repository / 'Data' / 'Curator' / '_history' / 'experiment_1_recent-high' / 'Backtest' / 'señal.csv'

    assert moved.read_text(encoding='utf-8') == 'a,b\n'
    assert not output.exists()
    assert (folder / 'Backtest' / '.gitkeep').exists()
    assert _git(repository, 'tag') == 'experiment-1-recent-high'
    assert experiment.main([*arguments, '--write']) == 1


def test_compare_names_each_difference(
    capsys: pytest.CaptureFixture,
    tmp_path: pathlib.Path,
) -> None:
    """
    The same `.csv` files give 0; a changed one and a lone one are named and give 1.
    """
    first = tmp_path / 'corrida uno'
    second = tmp_path / 'corrida dos'

    for folder in (first, second):
        folder.mkdir()
        (folder / 'a.csv').write_bytes(b'1\n')

    arguments = [
        'compare',
        str(first),
        str(second),
    ]

    assert experiment.main(arguments) == 0

    (second / 'a.csv').write_bytes(b'2\n')
    (second / 'b.csv').write_bytes(b'1\n')
    capsys.readouterr()

    assert experiment.main(arguments) == 1

    output = capsys.readouterr().out

    assert 'different: a.csv' in output
    assert 'only in the second: b.csv' in output


def test_find_blanks_folder_refuses_a_folder_missing_one(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    """
    A skill whose `references/` lacks a blank says which, rather than half open an experiment.
    """
    monkeypatch.setattr(
        experiment,
        'BLANKS_FOLDER',
        tmp_path,
    )

    with pytest.raises(experiment.Refusal, match='blueprint-template'):
        experiment.find_blanks_folder()


def test_mentions_lists_the_lines_that_state_a_count(
    capsys: pytest.CaptureFixture,
    strategy: pathlib.Path,
) -> None:
    """
    A whole number is found; one inside a longer number, or in a folder not searched, is not.
    """
    (strategy / 'RESULTS.md').write_text(
        'We ran 12 trials.\nA Sharpe of 0.12 and 112 names.\n',
        encoding='utf-8',
    )
    (strategy / 'Data').mkdir()
    (strategy / 'Data' / 'notes.md').write_text(
        '12\n',
        encoding='utf-8',
    )
    arguments = [
        'mentions',
        str(strategy),
        '12',
    ]

    assert experiment.main(arguments) == 0

    output = capsys.readouterr().out

    assert 'RESULTS.md:1:' in output
    assert '1 lines hold 12' in output


@pytest.mark.parametrize(
    'number',
    [
        2,
        11,
    ],
)
def test_new_numbers_the_blanks_and_keeps_experiment_one(
    number: int,
    capsys: pytest.CaptureFixture,
    fake_blanks: pathlib.Path,
    strategy: pathlib.Path,
) -> None:
    """
    A dry run writes nothing; with `--write` the experiment's own names take N, Experiment 1's stay.
    """
    for previous in range(2, number):
        (strategy / 'Experiments' / f'Experiment_{previous}').mkdir()

    arguments = [
        'new',
        str(strategy),
        str(number),
    ]
    target = strategy / 'Experiments' / f'Experiment_{number}'

    assert experiment.main(arguments) == 0
    assert not target.exists()

    capsys.readouterr()

    assert experiment.main([*arguments, '--write']) == 0

    output = capsys.readouterr().out
    notebook = (target / f'experiment_{number}_marimo.py').read_text(encoding='utf-8').split('\n')
    blueprint = (target / f'BLUEPRINT_{number}.md').read_text(encoding='utf-8')
    journal = (target / f'JOURNAL_{number}.md').read_text(encoding='utf-8')

    assert notebook[0] == f'    # Experiment {number}'
    assert notebook[2:4] == FAKE_BLANKS['experiment-notebook_marimo.py'].split('\n')[2:4]
    assert notebook[5] == f'    The hypothesis is in [`BLUEPRINT_{number}.md`](BLUEPRINT_{number}.md).'
    assert f'Experiments/Experiment_{number}/experiment_{number}_marimo.py' in notebook[6]
    assert notebook[7] == '    ## 1 · The panel'
    assert f'FINDINGS_{number}.md' in blueprint
    assert '`JOURNAL_1.md` chose' in blueprint
    assert 'Experiment 1 is the first rule.' in journal
    assert 'BLUEPRINT_1.md' in journal
    assert (target / 'Portfolio' / '.gitkeep').exists()
    assert f'experiment_{number}_marimo.py:3:' in output
    assert f'experiment_{number}_marimo.py:4:' in output
    assert output.count('to rewrite by hand') == 2


@pytest.mark.parametrize(
    'number',
    [
        1,
        3,
    ],
)
def test_new_refuses_an_experiment_that_is_there_or_skips_one(
    number: int,
    fake_blanks: pathlib.Path,
    strategy: pathlib.Path,
) -> None:
    """
    Experiment 1 is there and Experiment 2 is not, so neither 1 nor 3 is written.
    """
    arguments = [
        'new',
        str(strategy),
        str(number),
        '--write',
    ]
    before = sorted(strategy.rglob('*'))

    assert experiment.main(arguments) == 1
    assert sorted(strategy.rglob('*')) == before


def test_new_with_the_packaged_blanks_leaves_only_experiment_one_to_rewrite(
    capsys: pytest.CaptureFixture,
    strategy: pathlib.Path,
) -> None:
    """
    With the blanks the package ships, the only lines still naming Experiment 1's files are the ones
    printed and the benchmark's.
    """
    try:
        experiment.find_blanks_folder()
    except experiment.Refusal:
        pytest.skip('the blanks are not beside this copy of the script')

    arguments = [
        'new',
        str(strategy),
        '2',
        '--write',
    ]

    assert experiment.main(arguments) == 0

    target = strategy / 'Experiments' / 'Experiment_2'
    notebook = (target / 'experiment_2_marimo.py').read_text(encoding='utf-8')
    output = capsys.readouterr().out
    left = [
        position
        for position, line in enumerate(notebook.split('\n'), 1)
        if '_1' in line
    ]

    assert all(
        f'experiment_2_marimo.py:{position}:' in output
        for position in left
    )
    assert 'BLUEPRINT_2.md' in notebook


def _git(
    root: pathlib.Path,
    *arguments: str,
) -> str:
    """
    Run one git command that must succeed, and give its output.
    """
    command = [
        'git',
        '-C',
        str(root),
        *arguments,
    ]
    completed = subprocess.run(
        command,
        capture_output=True,
        encoding='utf-8',
        check=True,
    )
    output = completed.stdout.strip()

    return output


def _write_blanks(
    folder: pathlib.Path,
) -> None:
    """
    Write the fake blanks into a folder.
    """
    folder.mkdir(exist_ok=True)

    for name, text in FAKE_BLANKS.items():
        (folder / name).write_text(
            text,
            encoding='utf-8',
            newline='\n',
        )


def _write_summary(
    strategy: pathlib.Path,
) -> pathlib.Path:
    """
    A run's table of results inside the strategy.
    """
    source = strategy / 'Experiments' / 'Experiment_1' / 'Backtest' / 'summary.csv'
    source.write_text(
        SUMMARY,
        encoding='utf-8',
    )

    return source
