"""
Tests of place_home.py, the new-researcher skill's script: it writes the library server's entry in
a home's apm.yml and turns on the home's check before a send, and nothing else.
"""
import json
import pathlib
import shutil
import subprocess

import pytest

import place_home

__all__ = []

AWKWARD_FOLDER = "Sofía Pérez (work), #1 it's"
MANIFEST = '\n'.join([
    'name: kaxanuk-researcher',
    'version: 1.0.0',
    '',
    '# A comment that stays.',
    'dependencies:',
    '  apm: []',
    '  mcp: []',
    '',
    '# Another one.',
    'targets:',
    '  - claude',
    '',
])


@pytest.fixture
def home(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A small home under an awkward name, with no package installed for the user and no git settings.
    """
    user = tmp_path / 'user'
    user.mkdir()
    for variable in ('HOME', 'USERPROFILE'):
        monkeypatch.setenv(variable, str(user))
    monkeypatch.setenv('GIT_CONFIG_GLOBAL', str(user / 'gitconfig'))
    monkeypatch.setenv('GIT_CONFIG_NOSYSTEM', '1')
    folder = tmp_path / AWKWARD_FOLDER / 'Arya'
    folder.mkdir(parents=True)
    (folder / 'RESEARCHER.md').write_text('# Researcher\n', encoding='utf-8')
    (folder / 'apm.yml').write_bytes(MANIFEST.encode('utf-8'))

    return folder


@pytest.fixture
def package(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A package that holds the server, under an awkward name.
    """
    folder = tmp_path / AWKWARD_FOLDER / 'Researcher'
    server = folder / place_home.SERVER_SCRIPT
    server.parent.mkdir(parents=True)
    server.write_text('', encoding='utf-8')

    return folder


def test_a_list_on_one_line_is_refused(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    It never guesses at a list written on one line.
    """
    before = 'dependencies:\n  mcp: [io.github.example/other]\n'
    (home / 'apm.yml').write_bytes(before.encode('utf-8'))

    assert _run(
        home,
        package,
        '--write',
    ) == 1
    assert _manifest(home) == before


def test_another_hooks_path_is_left(
    home: pathlib.Path,
    package: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    Hooks the owner set elsewhere are not taken over.
    """
    _with_hook(home)
    _git(
        home,
        'config',
        'core.hooksPath',
        'mine',
    )

    assert _run(
        home,
        package,
        '--write',
    ) == 0
    assert _hooks_path(home) == 'mine'
    assert 'left as it is' in capsys.readouterr().out


def test_connect_and_write_do_not_go_together(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    One prints and the other writes, so asking for both is a usage error.
    """
    with pytest.raises(SystemExit) as stopped:
        _run(
            home,
            package,
            '--connect',
            '--write',
        )

    assert stopped.value.code == 2


def test_connect_prints_only_the_block_and_writes_nothing(
    home: pathlib.Path,
    package: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    Standard output is JSON another app takes, awkward paths whole; the home stays as it was.
    """
    _with_hook(home)

    assert _run(
        home,
        package,
        '--connect',
    ) == 0

    printed = capsys.readouterr()
    settings = json.loads(printed.out)
    entry = settings['mcpServers'][place_home.SERVER_NAME]
    assert list(settings) == ['mcpServers']
    assert entry['args'] == [
        'run',
        '--no-project',
        'python',
        '-I',
        (package / place_home.SERVER_SCRIPT).as_posix(),
        home.as_posix(),
    ]
    assert 'Sofía' in printed.out
    assert 'package: ' in printed.err
    assert _manifest(home) == MANIFEST
    assert _hooks_path(home) == ''


def test_connect_refuses_what_is_not_a_home(
    package: pathlib.Path,
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    No block is printed for a folder that is not a home.
    """
    assert _run(
        tmp_path,
        package,
        '--connect',
    ) == 1
    assert capsys.readouterr().out == ''


def test_connect_says_when_uv_is_not_found(
    home: pathlib.Path,
    package: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    The bare name is written, and the warning stays out of the block.
    """
    monkeypatch.setattr(
        shutil,
        'which',
        lambda name: None,
    )

    assert _run(
        home,
        package,
        '--connect',
    ) == 0

    printed = capsys.readouterr()
    settings = json.loads(printed.out)
    assert settings['mcpServers'][place_home.SERVER_NAME]['command'] == 'uv'
    assert 'uv was not found' in printed.err


def test_entry_is_added_at_the_end_of_a_list_at_the_keys_indent(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    A list written flush with its key takes the entry at the same indent.
    """
    before = '\n'.join([
        'dependencies:',
        '  mcp:',
        '  - name: first',
        '    command: one',
        '  apm: []',
        '',
    ])
    (home / 'apm.yml').write_bytes(before.encode('utf-8'))
    _run(
        home,
        package,
        '--write',
    )

    assert '    command: one\n  - name: researcher-library\n' in _manifest(home)
    assert _manifest(home).endswith('\n  apm: []\n')


def test_line_endings_stay_crlf(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    A file with CRLF endings keeps them, on every line.
    """
    windows = MANIFEST.replace(
        '\n',
        '\r\n',
    )
    (home / 'apm.yml').write_bytes(windows.encode('utf-8'))
    _run(
        home,
        package,
        '--write',
    )
    written = _manifest(home)

    assert 'researcher-library\r\n' in written
    assert written.count('\n') == written.count('\r\n')


@pytest.mark.parametrize('before', [
    'name: arya\n',
    'name: arya\ndependencies:\n  apm: []\ntargets:\n  - claude\n',
])
def test_missing_keys_are_added(
    home: pathlib.Path,
    package: pathlib.Path,
    before: str,
) -> None:
    """
    A manifest with no `dependencies:` or no `mcp:` gets them.
    """
    (home / 'apm.yml').write_bytes(before.encode('utf-8'))
    _run(
        home,
        package,
        '--write',
    )
    written = _manifest(home)

    assert 'dependencies:\n' in written
    assert '  mcp:\n    - name: researcher-library\n' in written
    assert _run(
        home,
        package,
        '--write',
    ) == 0
    assert _manifest(home) == written


def test_missing_server_is_refused(
    home: pathlib.Path,
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    A package without the server changes nothing.
    """
    assert _run(
        home,
        tmp_path / 'empty',
        '--write',
    ) == 1
    assert 'server is not there' in capsys.readouterr().err
    assert _manifest(home) == MANIFEST


def test_no_hook_setting_outside_a_top_level(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    A home inside another repository does not change that repository's settings.
    """
    _git(
        home.parent,
        'init',
        '--quiet',
    )
    _write_hook(home)
    _run(
        home,
        package,
        '--write',
    )

    assert _hooks_path(home.parent) == ''


def test_not_a_home_is_refused_and_usage_is_two(
    tmp_path: pathlib.Path,
) -> None:
    """
    A folder without RESEARCHER.md is refused; no argument at all is a usage error.
    """
    assert place_home.main([str(tmp_path)]) == 1

    with pytest.raises(SystemExit) as stopped:
        place_home.main([])

    assert stopped.value.code == 2


def test_old_entry_is_replaced_and_others_are_kept(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    An entry with an old path, even twice, becomes one; the owner's entries and comments stay.
    """
    before = '\n'.join([
        'dependencies:',
        '  mcp:',
        '    # mine',
        '    - name: first',
        '      command: one',
        '    - registry: false',
        '      name: researcher-library',
        '      # said once',
        '      args:',
        '        - /old/researcher_library.py',
        '    # before the last',
        '    - io.github.example/other',
        '    - {name: researcher-library, command: two}',
        '',
        'targets:',
        '  - claude',
        '',
    ])
    (home / 'apm.yml').write_bytes(before.encode('utf-8'))

    assert _run(
        home,
        package,
        '--write',
    ) == 0
    written = _manifest(home)

    assert written.count('name: researcher-library') == 1
    assert '/old/' not in written
    assert '      command: one\n' in written
    assert '    - io.github.example/other\n' in written
    comments = [
        '# mine',
        '# said once',
        '# before the last',
    ]
    for comment in comments:
        assert comment in written
    assert written.endswith('\ntargets:\n  - claude\n')


def test_second_run_says_nothing_to_change(
    home: pathlib.Path,
    package: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    Running it again changes nothing.
    """
    _run(
        home,
        package,
        '--write',
    )
    first = _manifest(home)
    capsys.readouterr()

    assert _run(
        home,
        package,
        '--write',
    ) == 0
    assert _manifest(home) == first
    assert 'nothing to change' in capsys.readouterr().out


@pytest.mark.parametrize(
    'other_entry',
    [
        '',
        '    - name: other\n      registry: false\n',
    ],
    ids=[
        'alone',
        'beside another server',
    ],
)
def test_server_is_left_out_where_no_assistant_takes_one(
    home: pathlib.Path,
    other_entry: str,
    package: pathlib.Path,
) -> None:
    """
    With Grok Build alone on the user's list our entry goes, and only it; once Codex is listed too, it
    is back.
    """
    listed = pathlib.Path.home() / '.apm' / 'apm.yml'
    listed.parent.mkdir()
    servers = f'mcp:\n{other_entry}' if other_entry else 'mcp: []\n'
    before = MANIFEST.replace(
        'mcp: []\n',
        servers,
    )
    (home / 'apm.yml').write_bytes(before.encode('utf-8'))
    _run(
        home,
        package,
        '--write',
    )
    with_server = _manifest(home)
    listed.write_text(
        'targets:\n  - grok-build\n  - agent-skills\n',
        encoding='utf-8',
    )
    exit_code = _run(
        home,
        package,
        '--write',
    )
    without_server = _manifest(home)
    listed.write_text(
        'targets:\n  - grok-build\n  - agent-skills\n  - codex\n',
        encoding='utf-8',
    )
    _run(
        home,
        package,
        '--write',
    )

    assert place_home.SERVER_NAME in with_server
    assert exit_code == 0
    assert without_server == before
    assert _manifest(home) == with_server


def test_the_check_before_a_send_is_turned_on(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    A home that is a repository and holds the hook gets core.hooksPath, once.
    """
    _with_hook(home)

    assert _run(
        home,
        package,
        '--write',
    ) == 0
    assert _hooks_path(home) == '.githooks'
    assert _run(
        home,
        package,
        '--write',
    ) == 0


def test_the_installed_package_comes_first(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    Without --package, the package installed for the user is the one, and it is said.
    """
    installed = pathlib.Path.home() / '.apm' / 'apm_modules' / 'KaxaNuk' / 'Researcher'
    server = installed / place_home.SERVER_SCRIPT
    server.parent.mkdir(parents=True)
    server.write_text('', encoding='utf-8')

    assert place_home.main([str(home), '--write']) == 0
    assert 'installed for the user' in capsys.readouterr().out
    assert server.as_posix() in _manifest(home)


def test_without_write_nothing_changes(
    home: pathlib.Path,
    package: pathlib.Path,
    capsys: pytest.CaptureFixture,
) -> None:
    """
    The first run only says what it would do.
    """
    assert _run(home, package) == 0
    assert _manifest(home) == MANIFEST
    assert 'run it again with --write' in capsys.readouterr().out


def test_writes_one_entry_and_keeps_every_other_line(
    home: pathlib.Path,
    package: pathlib.Path,
) -> None:
    """
    `mcp: []` becomes a list of one, its paths quoted and written with forward slashes.
    """
    assert _run(
        home,
        package,
        '--write',
    ) == 0
    written = _manifest(home)
    kept = MANIFEST.split('  mcp: []\n')
    server = (package / place_home.SERVER_SCRIPT).as_posix()

    assert written.startswith(f'{kept[0]}  mcp:\n    - name: researcher-library\n      registry: false\n')
    assert written.endswith(kept[1])
    assert f'        - -I\n        - "{server}"\n        - "{home.as_posix()}"\n' in written
    assert '\\' not in written
    assert '\r' not in written


def _git(
    folder: pathlib.Path,
    *arguments: str,
) -> None:
    """
    Run git in a folder, failing the test when it fails.
    """
    subprocess.run(
        [
            'git',
            '-C',
            str(folder),
            *arguments,
        ],
        check=True,
    )


def _hooks_path(
    folder: pathlib.Path,
) -> str:
    """
    The repository's core.hooksPath, empty when unset.
    """
    completed = subprocess.run(
        [
            'git',
            '-C',
            str(folder),
            'config',
            '--get',
            'core.hooksPath',
        ],
        capture_output=True,
        text=True,
    )

    return completed.stdout.strip()


def _manifest(
    folder: pathlib.Path,
) -> str:
    """
    The home's apm.yml as it is on disk.
    """
    content = (folder / 'apm.yml').read_bytes()

    return content.decode('utf-8')


def _run(
    folder: pathlib.Path,
    package_folder: pathlib.Path,
    *extra: str,
) -> int:
    """
    The script on a home, pointed at a package.
    """
    return place_home.main([
        str(folder),
        '--package',
        str(package_folder),
        *extra,
    ])


def _with_hook(
    folder: pathlib.Path,
) -> None:
    """
    Make the home a repository that holds the hook.
    """
    _git(
        folder,
        'init',
        '--quiet',
    )
    _write_hook(folder)


def _write_hook(
    folder: pathlib.Path,
) -> None:
    """
    Put a hook in the home.
    """
    (folder / '.githooks').mkdir()
    (folder / '.githooks' / 'pre-push').write_text(
        '#!/bin/sh\n',
        encoding='utf-8',
    )
