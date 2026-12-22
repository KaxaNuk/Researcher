"""
Tests for convert_document.py, with the converter replaced, so nothing is downloaded.
"""
import functools
import pathlib

import pytest

import convert_document

__all__ = []


@pytest.fixture
def home(
    tmp_path: pathlib.Path,
) -> pathlib.Path:
    """
    A home with office files and a PDF whose names hold accents, commas and spaces.
    """
    folder = tmp_path / 'my home, año'
    sources = folder / 'Sources' / 'Plans'
    sources.mkdir(parents=True)

    for name in (
        'Plan, año 2026.docx',
        'paper.pdf',
        'notes.txt',
    ):
        (sources / name).write_bytes(b'x')

    return folder


def test_converts_once_and_never_overwrites(
    home: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    The first run writes the text; the second refuses and leaves it.
    """
    monkeypatch.setattr(
        convert_document,
        'convert_text',
        lambda source: 'uno dos\r\ntrés',
    )
    arguments = [
        str(home),
        'Sources/Plans/Plan, año 2026.docx',
    ]
    target = home / '.extracts' / 'Plan_ano_2026' / 'document.md'

    assert convert_document.main(arguments) == 0

    written = target.read_bytes()
    expected = '<!-- converted from Sources/Plans/Plan, año 2026.docx -->\n\nuno dos\ntrés'

    assert written == expected.encode('utf-8')

    monkeypatch.setattr(
        convert_document,
        'convert_text',
        lambda source: 'other',
    )

    assert convert_document.main(arguments) == 1
    assert target.read_bytes() == written


@pytest.mark.parametrize(
    'failure',
    [
        ValueError('broken'),
        ImportError('markitdown'),
        None,
    ],
)
def test_failed_or_empty_conversion_writes_nothing(
    home: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    failure: Exception | None,
) -> None:
    """
    A converter that raises, is absent or returns no text exits 2.
    """
    monkeypatch.setattr(
        convert_document,
        'convert_text',
        functools.partial(
            _failing_convert,
            failure,
        ),
    )
    exit_code = convert_document.main([
        str(home),
        'Sources/Plans/Plan, año 2026.docx',
    ])

    assert exit_code == 2
    assert not (home / '.extracts').exists()


def test_out_outside_the_home_only(
    home: pathlib.Path,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    --out writes outside the home and is refused inside it.
    """
    monkeypatch.setattr(
        convert_document,
        'convert_text',
        lambda source: 'text',
    )
    base = [
        str(home),
        'Sources/Plans/Plan, año 2026.docx',
        '--out',
    ]
    inside = convert_document.main(base + [str(home / 'elsewhere')])
    outside = convert_document.main(base + [str(tmp_path / 'salida, aquí')])

    assert inside == 1
    assert outside == 0
    assert (tmp_path / 'salida, aquí' / 'document.md').is_file()

    attached = tmp_path / 'Contrato, año 2026.docx'
    attached.touch()
    before_the_go = convert_document.main([
        str(home),
        str(attached),
        '--out',
        str(tmp_path / 'antes'),
    ])
    written = (tmp_path / 'antes' / 'document.md').read_text(encoding='utf-8')

    assert before_the_go == 0
    assert written.startswith('<!-- converted from Contrato, año 2026.docx -->')


@pytest.mark.parametrize(
    ('source', 'said'),
    [
        ('Sources/Plans/paper.pdf', 'extract.py'),
        ('Sources/Plans/notes.txt', 'Only .docx'),
        ('Sources/Plans/absent.docx', 'No such file'),
        ('../outside.docx', '--out'),
        ('https://example.com/a.docx', 'web address'),
    ],
)
def test_refusals(
    home: pathlib.Path,
    capsys: pytest.CaptureFixture,
    source: str,
    said: str,
) -> None:
    """
    Each refusal exits 1, says why and writes nothing.
    """
    exit_code = convert_document.main([
        str(home),
        source,
    ])

    assert exit_code == 1
    assert said in capsys.readouterr().err
    assert not (home / '.extracts').exists()


def _failing_convert(
    failure: Exception | None,
    source: pathlib.Path,
) -> str:
    """
    Raise the failure, or return blank text.
    """
    if failure is not None:

        raise failure

    return '  \n'
