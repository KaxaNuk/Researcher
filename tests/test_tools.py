"""
The harness's own rules, in tools/: the Markdown rules, the version order, how a shared file of the
strategy template and its example is compared, the sentence a release's tag quotes, which APM
lines are a warning, how the record of each Lab library stands against its changelog, and what the
layout documents, the scripts' tests and the parity check must find.
"""
import pathlib
import subprocess

import pytest

import check
import install_check
import lab_versions
import release

__all__ = []

CHANGELOG = '\n'.join([
    '# Changelog for KaxaNuk-Researcher',
    '',
    '## [1.24.0] - 2026-10-27',
    'The package now carries its own checks, in one command, and releases itself from dev to',
    'main.',
    '',
    '**What to do differently:** nothing.',
    '',
    '## [1.23.2] - 2026-10-27',
    'An older entry.',
    '',
])
FAKE_AGENTS = '\n'.join([
    '# Agents',
    '',
    'The harness is `tools/check.py`; each example is `examples/<workshop>/<name>/`; `templates/gone/` left.',
    '',
])
FAKE_CONTRIBUTING = '\n'.join([
    '# Contributing',
    '',
    '## What is in here',
    '',
    '```',
    '.apm/skills/          every skill',
    '.assets/              the pictures',
    'tools/                the harness',
    'AGENTS.md, CLAUDE.md  the rules',
    'CONTRIBUTING.md       this file',
    '```',
    '',
    'It checks every skill, command, rule and agent the package holds, today 1, 1, 1 and 1, with no',
    "warning. On disk, `~/.claude/` holds the package's 1 skills and the home's, 1 commands, 1 rules.",
    '',
])
FAKE_FILES = (
    '.apm/agents/critic.agent.md',
    '.apm/instructions/style.instructions.md',
    '.apm/prompts/go.prompt.md',
    '.apm/skills/one/SKILL.md',
    '.apm/skills/one/scripts/tool.py',
    'CLAUDE.md',
    'tests/test_tool.py',
    'tools/check.py',
)


def test_a_description_over_the_limit_or_missing_is_a_problem(
    tmp_path: pathlib.Path,
) -> None:
    """
    A description of 400 characters passes, on one line or folded; one of 401, or none, is named with
    its length, and the folding mark and the line breaks do not count.
    """
    half = 'x' * 200
    pieces = {
        '.apm/prompts/long.prompt.md': f'---\ndescription: {half}{half}x\n# layer: base\n---\nText.\n',
        '.apm/prompts/short.prompt.md': f'---\ndescription: {half}{half}\n# layer: base\n---\nText.\n',
        '.apm/skills/long/SKILL.md': f'---\ndescription: >\n  {half}\n  {half}\nmetadata:\n---\nText.\n',
        '.apm/skills/none/SKILL.md': '---\nname: none\n---\ndescription: outside\n',
        '.apm/skills/short/SKILL.md': f'---\ndescription: >\n  {half}\n  {half[1:]}\nmetadata:\n---\n',
    }

    for relative_path, text in pieces.items():
        path = tmp_path / relative_path
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_text(
            text,
            encoding='utf-8',
        )

    named = [
        problem.split(';')[0]
        for problem in check.description_problems(tmp_path)
    ]

    assert named == [
        '.apm/prompts/long.prompt.md: a description of 401 characters',
        '.apm/skills/long/SKILL.md: a description of 401 characters',
        '.apm/skills/none/SKILL.md: a description of 0 characters',
    ]


def test_a_layout_count_that_differs_from_the_package_is_a_problem(
    tmp_path: pathlib.Path,
) -> None:
    """
    The counts CONTRIBUTING.md gives of the package's skills, commands, rules and agents agree with
    what .apm/ holds; a count that differs, or no count at all, is named.
    """
    _fake_package(
        tmp_path,
        FAKE_CONTRIBUTING.replace('today 1, 1, 1 and 1', 'today 2, 1, 1 and 1'),
    )
    wrong = check.layout_problems(
        tmp_path,
        [
            '.apm',
            'tools',
        ],
    )
    _fake_package(
        tmp_path,
        FAKE_CONTRIBUTING.replace('today 1, 1, 1 and 1', 'today'),
    )
    missing = check.layout_problems(
        tmp_path,
        [
            '.apm',
            'tools',
        ],
    )

    assert wrong[-1] == 'CONTRIBUTING.md says 2 skills; .apm/ holds 1'
    assert 'CONTRIBUTING.md says 2 skills; .apm/ holds 1' not in missing
    assert missing[-1].startswith('CONTRIBUTING.md gives no count')


def test_a_layout_names_every_root_entry_and_only_paths_that_exist(
    tmp_path: pathlib.Path,
) -> None:
    """
    A repository path AGENTS.md or CONTRIBUTING.md names that is not there, and a root entry git
    tracks that CONTRIBUTING.md's layout leaves out, are named; a placeholder path is not checked.
    """
    _fake_package(
        tmp_path,
        FAKE_CONTRIBUTING,
    )
    problems = check.layout_problems(
        tmp_path,
        [
            '.apm',
            'AGENTS.md',
            'CLAUDE.md',
            'CONTRIBUTING.md',
            'README.md',
            'tools',
        ],
    )

    assert problems == [
        'AGENTS.md names templates/gone/, which does not exist',
        "CONTRIBUTING.md's layout names .assets/, which does not exist",
        "CONTRIBUTING.md's layout leaves out README.md",
    ]


def test_a_long_line_tab_or_section_sign_in_added_lines_is_a_problem() -> None:
    """
    An added line over 100 columns, a literal tab and the section sign are each named.
    """
    text = '\n'.join([
        'a' * 101,
        'a\ttab',
        'see \N{SECTION SIGN} 3',
        'fine',
    ])
    problems = check.markdown_problems(
        'notes.md',
        text,
        {
            1,
            2,
            3,
            4,
        },
    )

    assert problems == [
        'notes.md:1: 101 columns, over 100',
        'notes.md:2: a literal tab',
        'notes.md:3: the section sign; write "section"',
    ]


def test_a_long_line_where_agents_md_allows_one_is_no_problem() -> None:
    """
    A table row, a line with a link or URL, the frontmatter, a fenced block and a strategy's record
    may run past 100 columns.
    """
    long_text = 'x' * 120
    text = '\n'.join([
        '---',
        f'description: {long_text}',
        '---',
        f'| a table row {long_text} |',
        f'a link [here](https://example.com/{long_text})',
        '```text',
        long_text,
        '```',
        '',
    ])
    problems = check.markdown_problems(
        'notes.md',
        text,
        set(range(1, 9)),
    )
    record_problems = check.markdown_problems(
        'Experiments/Experiment_1/JOURNAL_1.md',
        long_text,
        {1},
    )

    assert problems == []
    assert record_problems == []


def test_a_piece_with_no_layer_or_a_private_one_is_a_problem(
    tmp_path: pathlib.Path,
) -> None:
    """
    A skill's metadata or a command's comment gives its layer; none, or `own`, is named by its path,
    and a layer said outside the frontmatter does not count.
    """
    pieces = {
        '.apm/agents/reader.agent.md': '---\nname: reader\n# layer: investing\n---\nText.\n',
        '.apm/prompts/mine.prompt.md': '---\ndescription: Mine\n# layer: own\n---\nText.\n',
        '.apm/skills/good/SKILL.md': '---\nname: good\nmetadata:\n  layer: base\n---\nText.\n',
        '.apm/skills/none/SKILL.md': '---\nname: none\n---\n# layer: base\n',
    }

    for relative_path, text in pieces.items():
        path = tmp_path / relative_path
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_text(
            text,
            encoding='utf-8',
        )

    named = [
        problem.split(';')[0]
        for problem in check.layer_problems(tmp_path)
    ]

    assert named == [
        '.apm/prompts/mine.prompt.md: layer own',
        '.apm/skills/none/SKILL.md: layer missing',
    ]


def test_a_renamed_markdown_file_is_compared_with_its_former_path() -> None:
    """
    A rename maps the new path to the old one, so only its changed lines are checked; any other
    change maps to None.
    """
    name_status = '\0'.join([
        'M',
        'README.md',
        'R097',
        'examples/old/AGENTS.md',
        'examples/new/AGENTS.md',
        'A',
        'notes.md',
        '',
    ])

    paths = check.changed_markdown_paths(name_status)

    assert paths == {
        'README.md': None,
        'examples/new/AGENTS.md': 'examples/old/AGENTS.md',
        'notes.md': None,
    }


def test_a_script_with_no_test_file_is_named(
    tmp_path: pathlib.Path,
) -> None:
    """
    Each script a skill ships has its test file, tests/test_<its name>.py; one without is named.
    """
    _fake_package(
        tmp_path,
        FAKE_CONTRIBUTING,
    )
    (tmp_path / '.apm' / 'skills' / 'one' / 'scripts' / 'other.py').write_text(
        '',
        encoding='utf-8',
    )

    assert check.untested_scripts(tmp_path) == [
        '.apm/skills/one/scripts/other.py',
    ]


def test_an_agents_file_codex_would_cut_is_a_problem(
    tmp_path: pathlib.Path,
) -> None:
    """
    An AGENTS.md of 32 KiB passes, its line endings aside; one byte more is named with its size.
    """
    sizes = {
        'examples/bootcamp/long/AGENTS.md': check.INSTRUCTIONS_MAX_BYTES + 1,
        'templates/strategy/AGENTS.md': check.INSTRUCTIONS_MAX_BYTES,
    }

    for relative_path, size in sizes.items():
        path = tmp_path / relative_path
        path.parent.mkdir(parents=True)
        path.write_bytes(b'x' * (size - 1) + b'\r\n')

    problems = check.instruction_problems(tmp_path)

    assert len(problems) == 1
    assert problems[0].startswith('examples/bootcamp/long/AGENTS.md: 32769 bytes')


def test_an_example_gives_its_kind_by_its_library_or_its_marker(
    tmp_path: pathlib.Path,
) -> None:
    """
    An example holding Bibliotheca/ is a strategy; any other gives its kind by the marker line of its
    AGENTS.md; one with neither has no kind.
    """
    strategy = tmp_path / 'us-golden-flow'
    (strategy / 'Bibliotheca').mkdir(parents=True)
    library = tmp_path / 'señales'
    library.mkdir()
    (library / 'AGENTS.md').write_text(
        '# Agents\n\n<!-- kaxanuk-starting-point: python-library -->\n',
        encoding='utf-8',
    )
    unknown = tmp_path / 'notas'
    unknown.mkdir()

    assert check._example_kind(strategy) == 'strategy'
    assert check._example_kind(library) == 'python-library'
    assert check._example_kind(unknown) == ''


def test_apm_notices_are_no_warning_but_any_other_flagged_line_is() -> None:
    """
    APM's notice of a newer version is expected; a warning about the package is not.
    """
    completed = subprocess.CompletedProcess(
        args=['apm'],
        returncode=0,
        stdout='\n'.join([
            '[!] A new version of APM is available: 0.35.0 (current: 0.33.0)',
            '[!] skill backup replaced by another package',
            '[*] Installed 1 APM dependency',
        ]),
        stderr='',
    )
    warnings = install_check._warnings(
        completed,
        install_check.PROJECT_NOTICES,
    )

    assert warnings == ['APM warned: [!] skill backup replaced by another package']


def test_changelog_is_compared_up_to_its_first_entry(
    tmp_path: pathlib.Path,
) -> None:
    """
    A CHANGELOG's entries are each copy's own: only what comes before the first one is compared.
    """
    path = tmp_path / 'CHANGELOG.md'
    path.write_text(
        '\n'.join([
            '# Changelog',
            '',
            'Every notable change.',
            '',
            '## 0.17.9 (2026-10-27)',
            'An entry of its own.',
        ]),
        encoding='utf-8',
    )
    lines = check._comparable_lines(
        'CHANGELOG.md',
        path,
        is_template=False,
    )

    assert lines == [
        '# Changelog',
        'Every notable change.',
    ]


def test_hunks_name_each_place_two_copies_differ() -> None:
    """
    Each difference is the template's lines there and the example's, nothing for equal copies.
    """
    hunks = check._hunks(
        [
            'same',
            'template only',
            'same again',
        ],
        [
            'same',
            'example only',
            'same again',
        ],
    )
    no_hunks = check._hunks(
        ['same'],
        ['same'],
    )

    assert hunks == [
        {
            'example': ['example only'],
            'template': ['template only'],
        },
    ]
    assert no_hunks == []


def test_lab_versions_read_the_newest_dated_release_and_the_record() -> None:
    """
    The newest release is the first dated entry, `[Unreleased]` and undated ones aside; the record's
    *Latest* is a version, or `coming`; a skill names the build it was checked on.
    """
    changelog = '\n'.join([
        '## [Unreleased]',
        '## [0.6.0] - 2026-10-24',
        '## [0.5.0] - 2026-10-21',
        '',
    ])
    undated = '## [0.1.0] - unreleased\n'
    record = '\n'.join([
        '| Library | Step | What it does | Latest | How to get it |',
        '| **Attribution Analysis** | 6 | splits the return | 0.3.0 (2026-09-27) | in the Lab |',
        '| **Data Refinery** | 3 | cleans | *coming* | in the Lab |',
        '',
    ])
    skill = '---\nmetadata:\n  version: 0.7.0\n  library_version: 0.2.0\n---\n'

    assert lab_versions.newest_release(changelog) == '0.6.0'
    assert lab_versions.newest_release(undated) == ''
    assert lab_versions.recorded_latest(record, 'Attribution Analysis') == '0.3.0'
    assert lab_versions.recorded_latest(record, 'Data Refinery') == 'coming'
    assert lab_versions.recorded_latest(record, 'Data Analyzer') == ''
    assert lab_versions.skill_version(skill) == '0.2.0'


def test_lab_versions_say_how_each_record_stands() -> None:
    """
    A record older than the newest release is behind; one the changelog lacks is ahead; `coming`
    with a release is the owner's call; a skill checked on an older build is due a run.
    """
    library = lab_versions.LIBRARIES[0]
    changelog = '## [2.0.0] - 2026-09-27\n## [1.28.0] - 2026-09-02\n'
    skill = '  library_version: 1.28.0\n'
    cases = {
        '1.28.0': 'behind',
        '2.0.1': 'ahead',
        '*coming*': 'coming',
        '2.0.0': 'skill',
    }
    states = {
        latest: lab_versions.reading(
            library,
            changelog,
            f'| **{library.name}** | 3 | pulls | {latest} | free |\n',
            skill,
        ).state
        for latest
        in cases
    }
    checked = lab_versions.reading(
        library,
        changelog,
        f'| **{library.name}** | 3 | pulls | 2.0.0 | free |\n',
        '  library_version: 2.0.0\n',
    )

    assert states == cases
    assert checked.state == 'ok'
    assert checked.line.startswith('ok       Data Curator')


def test_marked_lines_are_left_out_markers_too() -> None:
    """
    The lines between an example's begin and end markers, and the markers, are the example's own.
    """
    lines = [
        'shared',
        '<!-- example: begin -->',
        'the example only',
        '<!-- example: end -->',
        'shared again',
        '# --- example: begin ---',
        'more of its own',
        '# --- example: end ---',
    ]

    assert check._unmarked_lines(lines) == [
        'shared',
        'shared again',
    ]


def test_objective_template_body_and_agents_banner_are_left_out(
    tmp_path: pathlib.Path,
) -> None:
    """
    The template's OBJECTIVE body, up to the rule that closes it, and its AGENTS.md status banner
    are what the example replaces.
    """
    objective = tmp_path / 'OBJECTIVE.md'
    objective.write_text(
        '\n'.join([
            '# Objective',
            '## The main idea',
            '*What belongs here.*',
            '---',
            '## The five parts',
        ]),
        encoding='utf-8',
    )
    agents = tmp_path / 'AGENTS.md'
    agents.write_text(
        '\n'.join([
            '# Agents',
            '> **Status: the template.** No strategy yet.',
            '> Replace this banner.',
            'Rules.',
        ]),
        encoding='utf-8',
    )

    assert check._comparable_lines(
        'OBJECTIVE.md',
        objective,
        is_template=True,
    ) == [
        '# Objective',
        '---',
        '## The five parts',
    ]
    assert check._comparable_lines(
        'AGENTS.md',
        agents,
        is_template=True,
    ) == [
        '# Agents',
        'Rules.',
    ]


def test_opening_sentence_joins_the_entry_first_paragraph() -> None:
    """
    The sentence a release's tag quotes is the newest entry's first paragraph, its lines joined.
    """
    sentence = release.opening_sentence(CHANGELOG)

    assert sentence == ' '.join([
        'The package now carries its own checks, in one command, and releases itself from dev to',
        'main.',
    ])


def test_parity_with_no_example_is_a_problem(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    A parity check that finds no worked example fails, rather than passing on nothing.
    """
    monkeypatch.setattr(
        check,
        '_examples',
        list,
    )
    result = check.check_parity()

    assert len(result.problems) == 1
    assert result.problems[0].startswith('no worked example found')


def test_private_words_are_found_case_aside() -> None:
    """
    A private word is found in any case; a text without one is not flagged.
    """
    words = [
        'Secretname',
        'D:/Private',
    ]

    assert check._holds_any(
        'see d:/private/notes',
        words,
    )
    assert not check._holds_any(
        'nothing here',
        words,
    )


def test_release_tag_and_message_follow_the_version() -> None:
    """
    A release of 1.24.0 is tagged v1.24.0, its message the version and the sentence.
    """
    planned = release.Release(
        commit='0' * 40,
        sentence='The package now checks itself.',
        version='1.24.0',
    )

    assert planned.tag == 'v1.24.0'
    assert planned.tag_message == '1.24.0: The package now checks itself.'


def test_version_key_orders_versions_by_number() -> None:
    """
    1.10.0 comes after 1.9.2, which a comparison of the text would get wrong.
    """
    assert check.version_key('1.10.0') > check.version_key('1.9.2')
    assert check.version_key('1.23.2') == [
        1,
        23,
        2,
    ]


def _fake_package(
    root: pathlib.Path,
    contributing: str,
) -> None:
    """
    A package with one skill, its script and the script's test, one command, rule and agent, its
    tools/, and the layout documents, AGENTS.md and the CONTRIBUTING.md given.
    """
    for relative_path in FAKE_FILES:
        path = root / relative_path
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_text(
            '',
            encoding='utf-8',
        )

    (root / 'AGENTS.md').write_text(
        FAKE_AGENTS,
        encoding='utf-8',
    )
    (root / 'CONTRIBUTING.md').write_text(
        contributing,
        encoding='utf-8',
    )
