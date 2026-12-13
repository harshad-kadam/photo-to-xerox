from __future__ import annotations

import fitz
from PIL import Image

from app.domain.enums import PageLayout
from app.services.pdf_service import PdfService
from tests.conftest import make_sample_pdf_bytes


def test_rasterize_pdf_and_build_layouts() -> None:
    pdf_service = PdfService()
    raw_pdf = make_sample_pdf_bytes(num_pages=3)
    pages = pdf_service.rasterize_pdf(raw_pdf, dpi=100, max_pages=10)
    assert len(pages) == 3

    pil_pages = [Image.new("L", (200, 300), color=255) for _ in range(4)]

    for layout, expected_pages in [
        (PageLayout.A4_SINGLE, 4),
        (PageLayout.TWO_UP, 2),
        (PageLayout.FOUR_UP, 1),
        (PageLayout.ID_CARD_2IN1, 2),
    ]:
        out_pdf = pdf_service.build_print_pdf(pil_pages, layout=layout, hole_punch_margin=True)
        assert out_pdf.startswith(b"%PDF-")
        with fitz.open(stream=out_pdf, filetype="pdf") as doc:
            assert doc.page_count == expected_pages
