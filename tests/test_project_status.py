"""
Tests for project_status.py on fake projects and homes.
"""
import json
import os
import pathlib
import subprocess

import pytest

import project_status

__all__ = []

IDENTITY = {
    'GIT_AUTHOR_DATE': '2026-01-02T12:00:00+00:00',
    'GIT_AUTHOR_EMAIL': 'tester@example.com',
    'GIT_AUTHOR_NAME': 'Tester',
    'GIT_COMMITTER_DATE': '2026-01-02T12:00:00+00:00',
    'GIT_COMMITTER_EMAIL': 'tester@example.com',
    'GIT_COMMITTER_NAME': 'Tester',
}


def test_git_line_counts_uncommitted(
    world: pathlib.Path,
) -> None:
    """
    A changed file is counted, never named.
    """
    project = world / 'work, año' / 'My-Tool'
    _write(
        project / 'module.py',
        'x = 1\n',
    )

    assert project_status.git_line(project) == 'last commit 2026-01-02, 1 uncommitted'


def test_json_and_another_notes_folder(
    world: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    --notes names another folder, and a missing root stays out of the JSON.
    """
    home = world / 'the home'
    sources = home / 'Sources'
    (sources / 'Projects').rename(sources / 'Lab')
    exit_code = project_status.main([
        str(home),
        str(world / 'work, año'),
        str(world / 'absent'),
        '--notes',
        'Sources/Lab',
        '--json',
    ])
    rows = json.loads(capsys.readouterr().out)

    assert exit_code == 0
    assert len(rows) == 4


def test_missing_notes_folder_is_one_line(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    A home with no folder of project notes is said so, without a traceback.
    """
    exit_code = project_status.main([
        str(tmp_path),
        str(tmp_path),
    ])

    printed = capsys.readouterr().out

    assert exit_code == 1
    assert len(printed.splitlines()) == 1


def test_report(
    world: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    Actions, git lines, loose copies and a missing root, each on a plain line.
    """
    exit_code = project_status.main([
        str(world / 'the home'),
        str(world / 'work, año'),
        str(world / 'absent'),
    ])
    printed = capsys.readouterr().out

    assert exit_code == 0
    assert 'no such folder: ' in printed
    assert 'My-Tool: last commit 2026-01-02, nothing uncommitted' in printed
    assert 'My-Tool CHANGELOG (there: 1.2.0) — bring the new copy' in printed
    assert 'My-Tool README (there: 1.2.0) — current' in printed
    assert 'My-Tool connector/README (there: 1.2.0) — current' in printed
    assert printed.count('My-Tool: ') == 1
    assert 'Plain: not a git repository' in printed
    assert 'no project found for: Org_2026_Gone_README.md' in printed
    assert '4 documents followed; 2 need something; 1 copies' in printed


@pytest.fixture
def world(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A repository project behind its copy, a plain folder project, and the home that follows both.
    """
    project = tmp_path / 'work, año' / 'My-Tool'
    _write(
        project / 'CHANGELOG.md',
        '# Changes\n\n## [1.2.0]\n\nnew\n',
    )
    _write(
        project / 'README.md',
        'read me\n',
    )
    _write(
        project / 'connector' / 'README.md',
        'connector\n',
    )
    _git(
        project,
        ['init'],
    )
    _git(
        project,
        [
            'add',
            '.',
        ],
    )
    _git(
        project,
        [
            'commit',
            '-m',
            'first',
        ],
    )
    _write(
        tmp_path / 'work, año' / 'Plain' / 'README.md',
        'plain\n',
    )
    notes = tmp_path / 'the home' / 'Sources' / 'Projects'
    _write(
        notes / 'Org_2026_My_Tool_CHANGELOG.md',
        '## [1.1.0]\n',
    )
    _write(
        notes / 'Org_2026_My_Tool_README.md',
        'read me\n',
    )
    _write(
        notes / 'Org_2026_My_Tool_connector_README.md',
        'connector\n',
    )
    _write(
        notes / 'Org_2026_Plain_README.md',
        'old\n',
    )
    _write(
        notes / 'Org_2026_Gone_README.md',
        'gone\n',
    )

    return tmp_path


def _git(
    folder: pathlib.Path,
    command: list[str],
) -> None:
    """
    Run git in a folder with a fixed identity.
    """
    subprocess.run(
        [
            'git',
            '-C',
            str(folder),
            '-c',
            'commit.gpgsign=false',
            '-c',
            'core.hooksPath=none',
            *command,
        ],
        capture_output=True,
        check=True,
        env={
            **os.environ,
            **IDENTITY,
        },
    )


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
