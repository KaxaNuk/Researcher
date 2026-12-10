"""
The deterministic half of read's ocr_pdf.py: where the searchable copy goes, which pages a list
asks for, where a point of the rendered page sits in the PDF, and the invisible text one line
becomes. The OCR engine and the renderer are stand-ins here, so the tests need neither.
"""
import importlib
import pathlib
import sys
import unittest.mock

__all__ = []

ENGINE_MODULES = (
    'numpy',
    'pypdfium2',
    'rapidocr_onnxruntime',
)
PDF_NAME = 'Pérez, Ana (2021) Señales.pdf'

with unittest.mock.patch.dict(
    sys.modules,
    {
        name: unittest.mock.MagicMock()
        for name
        in ENGINE_MODULES
    },
):
    ocr_pdf = importlib.import_module('ocr_pdf')


def test_copy_path_goes_beside_the_scan_or_in_the_folder_given(
    tmp_path: pathlib.Path,
) -> None:
    """
    The copy is `<the scan's name> (OCR).pdf`, beside the scan, or in the folder --out names.
    """
    scan = tmp_path / 'Sources' / 'Books' / PDF_NAME
    beside = ocr_pdf.copy_path(
        scan,
        None,
    )
    elsewhere = ocr_pdf.copy_path(
        scan,
        tmp_path / 'Bibliotheca',
    )

    assert beside == scan.parent / 'Pérez, Ana (2021) Señales (OCR).pdf'
    assert elsewhere == tmp_path / 'Bibliotheca' / 'Pérez, Ana (2021) Señales (OCR).pdf'


def test_line_content_writes_invisible_text_over_the_box() -> None:
    """
    A line becomes text in render mode 3, sized to its box, along the page, its parentheses escaped
    and its signs in Windows-1252.
    """
    geometry = ocr_pdf.PageGeometry(
        bottom=0,
        height=800,
        left=0,
        rotation=0,
        width=600,
    )
    line = ocr_pdf.TextLine(
        bottom=120,
        left=10,
        right=110,
        text='Señal (1) \N{MINUS SIGN}x',
        top=100,
    )
    operators = ocr_pdf.line_content(
        line,
        geometry,
    )

    assert operators.startswith(b'BT /KaxaNukOCR 16.00 Tf 3 Tr ')
    assert b' 1.0000 0.0000 0.0000 1.0000 10.0000 684.0000 Tm ' in operators
    assert b'(Se\xf1al \\(1\\) -x) Tj ET\n' in operators


def test_page_point_undoes_each_rotation() -> None:
    """
    A point 10 across and 20 down the page as shown lands where each rotation puts it in the PDF;
    a rotation PDFium does not use is taken as none.
    """
    places = {
        rotation: ocr_pdf.page_point(
            ocr_pdf.PageGeometry(
                bottom=0,
                height=800,
                left=0,
                rotation=rotation,
                width=600,
            ),
            10,
            20,
        )
        for rotation
        in (
            0,
            90,
            180,
            270,
            360,
            45,
        )
    }
    coordinates = {
        rotation: (
            point.x_position,
            point.y_position,
        )
        for rotation, point
        in places.items()
    }

    assert coordinates == {
        0: (
            10,
            780,
        ),
        90: (
            20,
            10,
        ),
        180: (
            590,
            20,
        ),
        270: (
            580,
            790,
        ),
        360: (
            10,
            780,
        ),
        45: (
            10,
            780,
        ),
    }


def test_parse_pages_reads_a_list_in_order_each_page_once() -> None:
    """
    No list is every page; a list keeps its order, each page once; an unreadable item, an empty
    range or a page outside the PDF is None.
    """
    assert ocr_pdf.parse_pages(
        None,
        3,
    ) == [
        1,
        2,
        3,
    ]
    assert ocr_pdf.parse_pages(
        '3,1-2,2',
        5,
    ) == [
        3,
        1,
        2,
    ]

    for refused in (
        '0',
        '6',
        'a',
        '2-1',
    ):
        assert ocr_pdf.parse_pages(
            refused,
            5,
        ) is None
