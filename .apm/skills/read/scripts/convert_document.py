# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["markitdown[docx,xlsx,pptx]==0.1.10"]
# ///
"""
Convert one Word, Excel or PowerPoint file to markdown, on this computer.

    uv run convert_document.py <home> "Sources/<folder>/<file>"
    uv run convert_document.py <home> "Sources/<folder>/<file>" --out <folder>

The text goes to <home>/.extracts/<the file's name in plain letters>/document.md, the cache the read
skill reads from; --out writes it to a folder outside the home instead, and is the only way to read
a file that is not in Sources/ yet, before the owner's go to copy it. The source is never changed,
and an earlier conversion is never written over: move it away to convert again.

It runs the markitdown converter, pinned to one version, with its Word, Excel and PowerPoint parts
only: no plugin, no language model, no web address. Nothing of the file leaves the computer. The
first run downloads the converter from PyPI.

Exit codes: 0 written · 1 refused: a web address, a file outside Sources/ with no --out, no such file, a PDF or
another kind, --out inside the home, or already converted · 2 the converter failed or is not
installed, it returned no text, or the command line cannot be read.
"""
import argparse
import hashlib
import importlib
import pathlib
import re
import sys
import unicodedata

__all__ = []

KINDS = frozenset({
    '.docx',
    '.pptx',
    '.xlsx',
})
MAXIMUM_SLUG_LENGTH = 80


def convert_text(
    source: pathlib.Path,
) -> str:
    """
    The markdown of one local file, by markitdown, imported here so the module loads without it.
    """
    markitdown = importlib.import_module('markitdown')
    converter = markitdown.MarkItDown(enable_plugins=False)
    result = converter.convert_local(source)

    return result.text_content


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Parse the command line, check the file and the target, then convert and write once.
    """
    _configure_console()
    parsed = _build_parser().parse_args(arguments)
    home = pathlib.Path(parsed.home).resolve()
    source = (home / parsed.source).resolve()
    default_folder = home / '.extracts' / slug(source.stem)
    folder = pathlib.Path(parsed.out).resolve() if parsed.out else default_folder
    target = folder / 'document.md'
    refusal = _refusal(
        parsed,
        home,
        source,
        target,
    )

    if refusal is not None:
        print(refusal, file=sys.stderr)

        return 1

    try:
        converted = convert_text(source)
    except ImportError:
        print('markitdown is not installed: run this with `uv run`; nothing written.', file=sys.stderr)

        return 2
    # The converter raises its own and its parsers' exceptions; each means nothing is written.
    except Exception as error:
        problem = f'The converter failed ({type(error).__name__}); nothing written.'
        print(problem, file=sys.stderr)

        return 2

    text = converted.replace('\r\n', '\n')

    if not text.strip():
        print('The converter returned no text; nothing written.', file=sys.stderr)

        return 2

    folder.mkdir(
        parents=True,
        exist_ok=True,
    )
    is_at_home = home in source.parents
    origin = source.relative_to(home).as_posix() if is_at_home else source.name

    with target.open(
        'x',
        encoding='utf-8',
        newline='\n',
    ) as document:
        document.write(f'<!-- converted from {origin} -->\n\n{text}')

    word_count = len(text.split())
    print(f'{word_count} words written to {target}')

    return 0


def slug(
    stem: str,
) -> str:
    """
    A file's name in plain letters and digits, other characters as `_`, cut to 80; a name with none
    of them, in another script, gets one made from its fingerprint.
    """
    decomposed = unicodedata.normalize(
        'NFKD',
        stem,
    )
    encoded = decomposed.encode(
        'ascii',
        'ignore',
    )
    underscored = re.sub(
        r'[^0-9A-Za-z]+',
        '_',
        encoded.decode(),
    )
    trimmed = underscored.strip('_')
    fingerprint = hashlib.sha256(stem.encode())
    plain = trimmed or f'document_{fingerprint.hexdigest()[:8]}'

    return plain[:MAXIMUM_SLUG_LENGTH]


def _build_parser() -> argparse.ArgumentParser:
    """
    The command line: the home, the file under it, and where else to write.
    """
    parser = argparse.ArgumentParser(
        prog='convert_document.py',
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'home',
        help='the home folder',
    )
    parser.add_argument(
        'source',
        help='the file, by its path under the home or its full path',
    )
    parser.add_argument(
        '--out',
        help='a folder outside the home to write to instead',
    )

    return parser


def _configure_console() -> None:
    """
    Print UTF-8 whatever the console's own encoding is.
    """
    for console_stream in (sys.stdout, sys.stderr):
        try:
            console_stream.reconfigure(
                encoding='utf-8',
                errors='replace',
            )
        except (AttributeError, ValueError):
            pass


def _refusal(
    parsed: argparse.Namespace,
    home: pathlib.Path,
    source: pathlib.Path,
    target: pathlib.Path,
) -> str | None:
    """
    Why the file is not converted, the first reason that applies, or None.
    """
    if '://' in parsed.source:

        return 'Only a file under Sources/ is converted, never a web address.'

    if home / 'Sources' not in source.parents and not parsed.out:

        return "A file outside the home's Sources/ needs --out, a folder outside the home."

    if not source.is_file():

        return f'No such file: {source}'

    if source.suffix.lower() == '.pdf':

        return "A PDF is not converted here: the read skill's extract.py reads it."

    if source.suffix.lower() not in KINDS:

        return f'Not converted here: {source.name}. Only .docx, .pptx and .xlsx are.'

    if parsed.out and (target.parent == home or home in target.parent.parents):

        return '--out is for a folder outside the home.'

    if target.exists():

        return f'Already converted, and never written over: {target}'

    return None


if __name__ == '__main__':
    sys.exit(main())
