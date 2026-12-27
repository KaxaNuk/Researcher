"""
Build the pitch deck in one language: join its slides, its charts and its design in one folder.

Run it from the repository's root. The last three lines use HyperFrames and the scripts of the
KaxaNuk `deck` skill; `present` says the address it serves the deck at, and stays open until it is
stopped. For Spanish, `es` and `US_Golden_Flow_Presentación`.

    uv run python Research_Insights/deck/build.py en --assets <your brand folder>
    npx hyperframes present Research_Insights/deck/Built/en
    uv run --no-project python -I <deck skill>/scripts/one_file.py <address>
        Research_Insights/US_Golden_Flow_Presentation.html
    uv run --no-project --with playwright --with pypdf python -I <deck skill>/scripts/pdf_pages.py
        <address> Research_Insights/US_Golden_Flow_Presentation.pdf

The fonts and the logos are the owner's brand, never committed here: `--assets` names the folder
that holds them — `fonts.css`, which names each font's file beside it, `logo.png` for the cream and
red slides and `logo-dark.png` for the dark ones. `Built/` is never committed.
"""

import argparse
import base64
import json
import pathlib
import re

import charts

__all__ = ["build"]

HERE = pathlib.Path(__file__).resolve().parent
LANGUAGES = ("en", "es")
PLACEHOLDER = re.compile(r"\{\{(?P<name>[a-z_]+)\}\}")

# The animation library the slideshow runs on, put inside the file when it is saved as one.
PLAYER = "https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"

# The weights each font's file is drawn at in the deck: the files hold every weight.
WEIGHTS = {
    "Archivo": "400 700",
    "Archivo Black": "400",
    "JetBrains Mono": "400 500",
}
FACE = re.compile(
    r"font-family: '(?P<family>[^']+)'.*?url\('(?P<file>[^']+)'\).*?unicode-range: U\+0000-00FF"
)

PROJECT = {
    "paths": {"assets": "assets"},
    "authoringSkill": "slideshow",
}


def build(language: str, assets: pathlib.Path) -> pathlib.Path:
    """Write the deck's folder in one language and return its path."""
    folder = HERE / "Built" / language
    folder.mkdir(parents=True, exist_ok=True)
    words = json.loads(_read(f"charts.{language}.json"))
    slides = PLACEHOLDER.sub(
        lambda match: getattr(charts, match["name"])(words),
        _read(f"deck.{language}.html"),
    )
    design = "".join(
        [
            _fonts(assets),
            _read("deck.css"),
            _logos(assets),
        ]
    )
    page = "".join(
        [
            f'<!doctype html><html lang="{language}"><head><meta charset="UTF-8">',
            '<meta name="viewport" content="width=1920, height=1080">',
            f'<title>US Golden Flow</title><script src="{PLAYER}"></script>',
            f"<style>{design}</style></head><body>{slides}",
            f"<script>{_read('deck.js')}</script></body></html>",
        ]
    )
    (folder / "index.html").write_text(page, encoding="utf-8")
    (folder / "hyperframes.json").write_text(json.dumps(PROJECT), encoding="utf-8")

    return folder


def _data(file: pathlib.Path, kind: str) -> str:
    """Return a file as an address that holds it whole."""
    coded = base64.b64encode(file.read_bytes())

    return f"data:{kind};base64,{coded.decode()}"


def _fonts(assets: pathlib.Path) -> str:
    """Return the design's fonts, the file of each that holds English and Spanish letters."""
    listed = (assets / "fonts.css").read_text(encoding="utf-8")
    files = {}
    for line in listed.splitlines():
        found = FACE.search(line)
        if found:
            files.setdefault(found["family"], found["file"])

    faces = []
    for family, weight in WEIGHTS.items():
        source = _data(assets / files[family], "font/woff2")
        faces.append(
            "".join(
                [
                    f'@font-face{{font-family:"{family}";font-weight:{weight};',
                    f'src:url({source}) format("woff2")}}\n',
                ]
            )
        )

    return "".join(faces)


def _logos(assets: pathlib.Path) -> str:
    """Return the logo for each colour of slide; on red it is turned white."""
    dark = _data(assets / "logo-dark.png", "image/png")
    light = _data(assets / "logo.png", "image/png")

    return "".join(
        [
            f".dark .brand{{background-image:url({dark})}}\n",
            f".cream .brand,.red .brand{{background-image:url({light})}}\n",
            ".red .brand{filter:brightness(0) invert(1)}\n",
        ]
    )


def _main() -> None:
    """Read the command line and build."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=LANGUAGES)
    parser.add_argument(
        "--assets",
        type=pathlib.Path,
        required=True,
    )
    arguments = parser.parse_args()
    print(build(arguments.language, arguments.assets))


def _read(name: str) -> str:
    """Return one of the deck's own files."""
    return (HERE / name).read_text(encoding="utf-8")


if __name__ == "__main__":
    _main()
