"""
A deck's one HTML file walked with the arrow key, from its first slide to its last and back, in
Chrome or Edge with no window and no internet: what its reader will do, done before they do.

    uv run --no-project --with playwright python -I walk_deck.py "D:/Decks/Q3 review/export/Q3 review.html" "D:/Decks/Q3 review/index.html"

What it does
    the slides    reads the list of slides from the deck's own `index.html`, and their steps
    the walk      opens the one HTML file offline, presses the right arrow until the end and the
                  left one back, and notes each slide that shows
    the answer    says how many slides were built and how many were seen, and names the missing

A file can open well and hold another deck, or stop after a few slides: `check` and the PDF pass on
both.  It reads a deck whose slide on screen carries the class `on`, as the `deck` skill builds
them, writes nothing and sends nothing.
Exit codes: 0 every slide seen, in order, both ways · 1 usage: a file that does not exist, no list
of slides, no browser · 2 a slide missing, out of order, or an error in the page.
"""
import argparse
import json
import pathlib
import re
import sys

import typing

__all__ = [
    'built_slides',
    'main',
    'missing_slides',
]

BROWSER_CHANNELS = (
    'chrome',
    'msedge',
)
ISLAND = re.compile(
    r'<script[^>]*type=["\']application/hyperframes-slideshow\+json["\'][^>]*>(.*?)</script>',
    re.IGNORECASE | re.DOTALL,
)
LOAD_MILLISECONDS = 3000
SPARE_PRESSES = 3
STEP_MILLISECONDS = 300
VISIBLE_SLIDE = '(document.querySelector(".scene.on") || {}).id || ""'


def built_slides(
    deck: str,
) -> dict[str, int]:
    """
    Each slide of the deck's main line, in order, with how many steps it reveals.
    """
    island = ISLAND.search(deck)

    if island is None:

        return {}

    listed = json.loads(island.group(1))
    slides = listed.get('slides', [])

    return {
        slide['sceneId']: len(slide.get('fragments', []))
        for slide in slides
    }


def main(
    arguments: list[str] | None = None,
) -> int:
    """
    Walk the file and say what was seen.
    """
    parser = argparse.ArgumentParser(
        description='Walk a deck saved as one HTML file, slide by slide.',
    )
    parser.add_argument(
        'html_file',
        type=pathlib.Path,
    )
    parser.add_argument(
        'deck_file',
        type=pathlib.Path,
    )
    parsed = parser.parse_args(arguments)

    for path in (parsed.html_file, parsed.deck_file):

        if not path.is_file():
            print(f'no such file: {path}')

            return 1

    deck = parsed.deck_file.read_text(encoding='utf-8')
    built = built_slides(deck)

    if not built:
        print(f'no list of slides in {parsed.deck_file}')

        return 1

    steps = sum(built.values())
    presses = len(built) + steps + SPARE_PRESSES
    walked = _walk(
        parsed.html_file,
        presses=presses,
    )

    if walked is None:
        print('no Chrome or Edge on this computer')

        return 1

    return _report(
        list(built),
        walked,
    )


def missing_slides(
    built: list[str],
    seen: list[str],
) -> list[str]:
    """
    The slides that were built and never shown.
    """
    return [
        slide
        for slide in built
        if slide not in seen
    ]


def _browser(
    chromium: typing.Any,
) -> typing.Any:
    """
    The first browser already on this computer, or nothing.
    """
    for channel in BROWSER_CHANNELS:
        try:

            return chromium.launch(channel=channel)

        except Exception as error:  # noqa: BLE001 - playwright's own error, imported only to walk
            print(f'{channel}: {type(error).__name__}')

    return None


def _press(
    page: typing.Any,
    frame: typing.Any,
    key: str,
    presses: int,
) -> list[str]:
    """
    The slides shown while a key is pressed, each named once while it stays.
    """
    seen = [
        frame.evaluate(VISIBLE_SLIDE),
    ]

    for _ in range(presses):
        page.keyboard.press(key)
        page.wait_for_timeout(STEP_MILLISECONDS)
        shown = frame.evaluate(VISIBLE_SLIDE)

        if shown != seen[-1]:
            seen.append(shown)

    return seen


def _report(
    built: list[str],
    walked: dict[str, list[str]],
) -> int:
    """
    Print what was built, what was seen and what is wrong, and give the exit code.
    """
    forward = walked['forward']
    back = walked['back']
    built_count = len(built)
    forward_count = len(forward)
    back_count = len(back)
    print(f'built {built_count}, seen {forward_count} forward and {back_count} back')
    missing = missing_slides(
        built,
        forward,
    )

    if missing:
        names = ', '.join(missing)
        print(f'never shown: {names}')

    for error in walked['errors']:
        print(f'error in the page: {error}')

    backwards = back[::-1]
    whole = forward == built and backwards == built

    if not whole and not missing:
        print('shown out of order, or a slide that is not in the list')

    return 0 if whole and not walked['errors'] else 2


def _walk(
    html_file: pathlib.Path,
    presses: int,
) -> dict[str, list[str]] | None:
    """
    Open the file offline and go through it, forward and back.
    """
    import playwright.sync_api

    errors = []

    with playwright.sync_api.sync_playwright() as player:
        browser = _browser(player.chromium)

        if browser is None:

            return None

        context = browser.new_context(offline=True)
        page = context.new_page()
        page.on(
            'pageerror',
            lambda error: errors.append(str(error)),
        )
        resolved = html_file.resolve()
        address = resolved.as_uri()
        page.goto(address)
        page.wait_for_timeout(LOAD_MILLISECONDS)
        # The player shows the deck inside a frame; a deck saved without one is its own page.
        frame = page.frames[-1]
        forward = _press(
            page,
            frame,
            key='ArrowRight',
            presses=presses,
        )
        back = _press(
            page,
            frame,
            key='ArrowLeft',
            presses=presses,
        )
        browser.close()

    return {
        'back': back,
        'errors': errors,
        'forward': forward,
    }


if __name__ == '__main__':
    sys.exit(main())
