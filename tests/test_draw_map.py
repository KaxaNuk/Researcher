"""
The home drawn as one page, templates/researcher/draw_map.py: it opens alone, says what the home
holds, and never shows what is restricted or the name of what is confidential.
"""
import importlib.util
import pathlib
import re
import types

import pytest

__all__ = []

REPOSITORY = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPOSITORY / 'templates' / 'researcher' / 'draw_map.py'

RESEARCHER = """# Arya

## Who

**Name:** Arya

## What you are reading for

- **1.** Does momentum persist?
- **2.** What does it cost?
"""

SCORECARD = """# Scorecard

| Date | Version | Test | Result | State | To improve |
| --- | --- | --- | --- | --- | --- |
| 2026-01-01 | 1.0.0 | Reads | saw Obsidiana | passed | - |
| 2026-01-02 | 1.0.0 | Finds | read Zafiro | partly | - |
| 2026-01-03 | 1.0.0 | Connects | found the link | passed | - |
"""


def test_the_page_opens_alone_and_keeps_what_is_private(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    The page loads nothing from the internet, counts the notes, names the question nobody read for, and
    holds neither a restricted note's name nor a confidential one's, the changelog and the scorecard
    included.
    """
    home = _home(tmp_path)
    module = _load_script()
    monkeypatch.setattr(
        module,
        'HOME',
        home,
    )
    page = module.draw(REPOSITORY)
    loaded = re.findall(r'(?:src|href)="(https?:[^"]*)"', page)

    assert loaded == []
    assert 'Arya' in page
    assert 'Does momentum persist?' in page
    assert '<strong>Nothing read yet for:</strong> 2.' in page
    assert 'Momentum in plain words' in page
    assert 'Cleaned the index.' in page
    assert 'found the link' in page
    assert 'Zafiro' not in page
    assert 'Obsidiana' not in page


def _home(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A small home: a note, a page, a confidential page and a restricted note.
    """
    home = tmp_path / 'Casa de Arya, prueba'
    files = {
        'RESEARCHER.md': RESEARCHER,
        'AGENTS.md': '# Agents',
        'CHANGELOG.md': '# Changelog\n\n## 2026-01-03\n\n- Read Obsidiana.\n- Wrote Zafiro.\n- Cleaned the index.\n',
        'Work/Tests/Scorecard.md': SCORECARD,
        'Knowledge/Finance/Perez_2021.md': (
            '---\nlocal_copy: Sources/Papers/Perez_2021.pdf\n---\n# Perez\n\n## Why it is here\n\nQuestion 1.\n'
        ),
        'Knowledge/Finance/Momentum.md': '---\ntype: concept\n---\n# Momentum in plain words\n',
        'Knowledge/Finance/Zafiro.md': '---\ntype: concept\nsensitivity: confidential\n---\n# Zafiro\n',
        'Knowledge/Finance/Obsidiana.md': '---\nlocal_copy: none\nsensitivity: restricted\n---\n# Obsidiana\n',
    }

    for name, text in files.items():
        path = home / name
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_text(text, encoding='utf-8')

    return home


def _load_script() -> types.ModuleType:
    """
    The template's script as a module, which no import path names.
    """
    spec = importlib.util.spec_from_file_location('draw_map', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module
