"""
A deck's one HTML file walked, walk_deck.py: the slides and their steps read from the deck's own
list, the ones never shown named, and a file or a list that is not there told apart.
"""
import pathlib

import pytest

import walk_deck

__all__ = []

DECK = ''.join([
    '<html><body>',
    '<script type="application/hyperframes-slideshow+json">',
    '{"slides": [{"sceneId": "cover"}, {"sceneId": "plan", "fragments": [1, 2]}],',
    ' "slideSequences": [{"id": "more", "slides": [{"sceneId": "aside"}]}]}',
    '</script>',
    '</body></html>',
])


def test_a_file_that_is_not_there_exits_one(
    tmp_path: pathlib.Path,
) -> None:
    """
    Neither file is opened by a guess: a missing one exits 1.
    """
    exit_code = walk_deck.main([
        str(tmp_path / 'deck.html'),
        str(tmp_path / 'index.html'),
    ])

    assert exit_code == 1


def test_a_page_with_no_list_of_slides_exits_one(
    tmp_path: pathlib.Path,
) -> None:
    """
    With no list there is nothing to compare the walk with.
    """
    page = tmp_path / 'index.html'
    page.write_text(
        '<html><body></body></html>',
        encoding='utf-8',
    )
    exit_code = walk_deck.main([
        str(page),
        str(page),
    ])

    assert exit_code == 1


def test_a_slide_never_shown_is_named() -> None:
    """
    The slides built and not seen are named, in the deck's order.
    """
    missing = walk_deck.missing_slides(
        [
            'cover',
            'plan',
            'close',
        ],
        ['cover', 'close'],
    )

    assert missing == ['plan']


@pytest.mark.parametrize(
    (
        'back',
        'errors',
        'expected',
    ),
    [
        (
            ['plan', 'cover'],
            [],
            0,
        ),
        (
            ['plan'],
            [],
            2,
        ),
        (
            ['plan', 'cover'],
            ['TypeError'],
            2,
        ),
    ],
)
def test_only_a_whole_walk_passes(
    back: list[str],
    errors: list[str],
    expected: int,
) -> None:
    """
    A slide lost on the way back or an error in the page fails a walk that went forward whole.
    """
    exit_code = walk_deck._report(
        ['cover', 'plan'],
        {
            'back': back,
            'errors': errors,
            'forward': ['cover', 'plan'],
        },
    )

    assert exit_code == expected


def test_the_main_line_is_read_with_its_steps() -> None:
    """
    Branches are left out, since the arrow never enters one, and each slide's steps are counted.
    """
    assert walk_deck.built_slides(DECK) == {'cover': 0, 'plan': 2}
