"""
Who each piece of a home is for, check_layers.py: every piece says a layer, and no shared piece
names something private, which is never printed.
"""
import pathlib

import pytest

import check_layers

__all__ = []

RESEARCHER = '\n'.join([
    '**Name:** Sofía',
    '',
    '**Works for:** Begoña Muñoz, writes.',
    '',
    '## The strategies and projects it works on',
    '',
    '| Strategy or project | Path | State |',
    '| --- | --- | --- |',
    '| Proyecto Águila — the eagle | x | live |',
    '| Open Tool | y | live |',
    '| *none listed* | — | — |',
    '| <a project> | — | — |',
    '',
    '## Other',
    '',
    '| Not a project | z |',
    '',
])


def make_home(
    tmp_path: pathlib.Path,
    files: dict[str, str],
) -> pathlib.Path:
    """
    A home with the files given, by their paths from its root.
    """
    home = tmp_path / 'Casa, de Begoña'
    (home / '.apm').mkdir(parents=True)

    for name, text in files.items():
        path = home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    return home


def skill(
    name: str,
    layer: str,
    body: str = '',
) -> str:
    """
    A SKILL.md with a layer under metadata, or none.
    """
    metadata = f'metadata:\n  layer: {layer}\n' if layer else ''
    text = f'---\nname: {name}\n{metadata}---\n\n{body}\n'

    return text


def test_a_folder_with_no_apm_is_usage(
    tmp_path: pathlib.Path,
) -> None:
    """
    No `.apm/` exits 1.
    """
    assert check_layers.main([str(tmp_path)]) == 1


def test_a_home_with_every_layer_said_passes(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    Frontmatter, comment lines and a server's comment all say a layer; public and short names pass.
    """
    home = make_home(tmp_path, {
        '.apm/skills/notas/SKILL.md': skill(
            'notas',
            'base',
            'Open Tool, Not a project, Al, none listed.',
        ),
        '.apm/instructions/estilo.instructions.md': '---\n# layer: investing\n---\nx\n',
        '.apm/mcp/mi_server.py': '#!/usr/bin/env python\n"""\nx\n"""\n# layer: base\n',
        'AGENTS.md': '`notas` `mi-server`',
        'RESEARCHER.md': RESEARCHER,
        'settings.yml': 'public_names:\n  - Open Tool\nprivate_names:\n  - Al\n',
    })

    assert check_layers.main([str(home)]) == 0
    assert '3 pieces: 2 base, 1 investing, 0 own; 0 to fix' in capsys.readouterr().out


def test_a_private_name_is_located_and_never_printed(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    The owner, a project, a private name and an own piece are each found, none shown.
    """
    home = make_home(tmp_path, {
        '.apm/skills/notas/SKILL.md': skill(
            'notas',
            'base',
            'Begoña\nproyecto águila\nAcme Sur\nsecreta',
        ),
        '.apm/skills/notas/Acme Sur.txt': 'Muñoz Begoña Muñoz',
        '.apm/skills/secreta/SKILL.md': skill('secreta', 'own'),
        'AGENTS.md': '`notas`',
        'RESEARCHER.md': RESEARCHER,
        'settings.yml': 'private_names:\n  - "Acme Sur"\n',
    })

    assert check_layers.main([str(home)]) == 1

    output = capsys.readouterr().out

    private = [
        'Acme',
        'Begoña',
        'secreta',
        'Águila',
        'águila',
    ]

    for name in private:
        assert name not in output

    assert 'SKILL.md:7: a base piece names something private (the owner' in output
    assert 'private_names, in settings.yml' in output
    assert 'a piece marked own' in output
    assert 'a project, in RESEARCHER.md' in output
    assert '[private].txt:1' in output


@pytest.mark.parametrize(
    ('manifest', 'name'),
    [
        ('name: ayudante\n', 'ayudante'),
        ('name: kaxanuk-researcher\n', 'sofia'),
    ],
)
def test_the_researcher_alone_needs_no_layer(
    tmp_path: pathlib.Path,
    manifest: str,
    name: str,
) -> None:
    """
    A home holding only the researcher's agent and skill takes them as own.
    """
    home = make_home(tmp_path, {
        f'.apm/agents/{name}.agent.md': skill(name, ''),
        f'.apm/skills/{name}/SKILL.md': skill(name, ''),
        'RESEARCHER.md': RESEARCHER,
        'apm.yml': manifest,
    })

    assert check_layers.main([str(home)]) == 0


def test_with_another_piece_the_researcher_says_its_layer(
    tmp_path: pathlib.Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """
    Beside another piece, one with no layer is a fault, and a wrong name too.
    """
    home = make_home(tmp_path, {
        '.apm/agents/ayudante.agent.md': skill('otro', ''),
        '.apm/prompts/hola.prompt.md': '# layer: own\n',
        'apm.yml': 'name: ayudante\n',
    })

    assert check_layers.main([str(home)]) == 1

    output = capsys.readouterr().out

    assert 'says no layer' in output
    assert 'calls itself `otro`' in output


def test_without_the_projects_heading_there_are_no_projects(
    tmp_path: pathlib.Path,
) -> None:
    """
    A table elsewhere in RESEARCHER.md is not the projects table.
    """
    home = make_home(tmp_path, {
        '.apm/skills/notas/SKILL.md': skill(
            'notas',
            'base',
            'Comida',
        ),
        'AGENTS.md': '`notas`',
        'RESEARCHER.md': '| Comida | x |\n| --- | --- |\n',
    })

    assert check_layers.main([str(home)]) == 0
