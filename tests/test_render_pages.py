"""
The deterministic half of read's render_pages.py: where a PDF's images go, how each is named, which
pages a list asks for, which part of a page a region is, and the slug its folder takes, the one
extract.py gives a PDF's folder. The renderer is a stand-in here, so the tests need none.
"""
import importlib
import pathlib
import sys
import tempfile
import unittest.mock

import extract

__all__ = []

PDF_NAME = 'Pérez, Ana (2021) Señales — Común.pdf'

with unittest.mock.patch.dict(
    sys.modules,
    {
        'pypdfium2': unittest.mock.MagicMock(),
    },
):
    render_pages = importlib.import_module('render_pages')


def test_default_folder_is_a_folder_of_its_own_in_the_temporary_folder() -> None:
    """
    A PDF's images go to `kaxanuk-pages/<slug>/` in the system's temporary folder, never into a
    library.
    """
    folder = render_pages.default_folder(pathlib.Path('Sources') / 'Books' / PDF_NAME)
    temporary = pathlib.Path(tempfile.gettempdir())

    assert folder == temporary / 'kaxanuk-pages' / 'Perez_Ana_2021_Senales_Comun'


def test_image_name_gives_the_page_and_the_region_in_percent() -> None:
    """
    A page is `p052.png`; a part of it adds its edges in whole percent, left, top, right, bottom.
    """
    region = render_pages.Region(
        bottom=0.7,
        left=0,
        right=1,
        top=0.4,
    )

    assert render_pages.image_name(
        52,
        None,
    ) == 'p052.png'
    assert render_pages.image_name(
        52,
        region,
    ) == 'p052_0-40-100-70.png'


def test_parse_pages_reads_a_list_in_order_each_page_once() -> None:
    """
    A list keeps its order, each page once; an unreadable item or a page outside the PDF is None.
    """
    assert render_pages.parse_pages(
        '52,60-62',
        100,
    ) == [
        52,
        60,
        61,
        62,
    ]
    assert render_pages.parse_pages(
        '60,52,60',
        100,
    ) == [
        60,
        52,
    ]

    for refused in (
        '101',
        '0',
        'x',
        '',
    ):
        assert render_pages.parse_pages(
            refused,
            100,
        ) is None


def test_parse_region_takes_four_ordered_fractions_only() -> None:
    """
    `L,T,R,B` is a region when its four numbers lie from 0 to 1, left before right and top above
    bottom; anything else is None.
    """
    assert render_pages.parse_region('0,0.4,1,0.7') == render_pages.Region(
        bottom=0.7,
        left=0,
        right=1,
        top=0.4,
    )

    for refused in (
        '0.5,0,0.4,1',
        '0,0.7,1,0.4',
        '0,0,1',
        '0,a,1,1',
        '0,0,1,1.2',
    ):
        assert render_pages.parse_region(refused) is None


def test_slugify_names_the_folder_as_extract_does() -> None:
    """
    The images' folder takes the slug extract.py gives the PDF's folder: ASCII words joined by
    underscores, at most 80 characters, and `Untitled` for a name with none.
    """
    long_name = ' '.join(['Señales'] * 20)

    assert render_pages.slugify('Pérez, Ana (2021) Señales — Común') == extract.slugify(
        'Pérez, Ana (2021) Señales — Común',
        80,
    )
    assert render_pages.slugify(long_name) == extract.slugify(
        long_name,
        80,
    )
    assert render_pages.slugify('—') == 'Untitled'
