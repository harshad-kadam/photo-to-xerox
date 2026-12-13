from __future__ import annotations

import io
from typing import List

import cv2
import fitz  # PyMuPDF
import numpy as np
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from app.core.exceptions import ProcessingError, ValidationError
from app.domain.enums import PageLayout


class PdfService:
    """Handles PDF page rasterization and print-ready A4 PDF layout composition."""

    def rasterize_pdf(
        self,
        pdf_bytes: bytes,
        *,
        dpi: int = 200,
        max_pages: int = 30,
    ) -> List[np.ndarray]:
        """Render each page of a PDF into a BGR numpy image in memory."""
        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        except Exception as exc:
            raise ProcessingError("Failed to open PDF document. File may be corrupted or encrypted.") from exc

        try:
            if doc.is_encrypted:
                raise ValidationError("Password-protected PDFs are not supported.")
            if doc.page_count == 0:
                raise ValidationError("PDF document contains zero pages.")
            if doc.page_count > max_pages:
                raise ValidationError(
                    f"PDF has {doc.page_count} pages, exceeding the limit of {max_pages} pages."
                )

            zoom = dpi / 72.0
            matrix = fitz.Matrix(zoom, zoom)
            pages: List[np.ndarray] = []
            for page in doc:
                pix = page.get_pixmap(matrix=matrix, alpha=False)
                arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                if pix.n == 3:
                    pages.append(cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))
                elif pix.n == 1:
                    pages.append(cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR))
                else:
                    pages.append(cv2.cvtColor(arr[:, :, :3], cv2.COLOR_RGB2BGR))
            return pages
        finally:
            doc.close()

    def build_print_pdf(
        self,
        images: List[Image.Image],
        *,
        layout: PageLayout = PageLayout.A4_SINGLE,
        hole_punch_margin: bool = False,
    ) -> bytes:
        """Compose processed PIL images into an A4 print-ready PDF."""
        if not images:
            raise ValidationError("At least one page is required to build a PDF.")

        buf = io.BytesIO()
        page_w, page_h = A4
        c = canvas.Canvas(buf, pagesize=A4)
        c.setTitle("XeroxPrep AI Print-Ready Document")
        c.setCreator("XeroxPrep AI")

        left_margin = 22 * mm if hole_punch_margin else 8 * mm
        right_margin = 8 * mm
        top_margin = 8 * mm
        bottom_margin = 8 * mm
        usable_w = page_w - left_margin - right_margin
        usable_h = page_h - top_margin - bottom_margin

        if layout == PageLayout.ID_CARD_2IN1:
            self._draw_id_card_layout(c, images, left_margin, bottom_margin, usable_w, usable_h)
        elif layout == PageLayout.TWO_UP:
            self._draw_grid_layout(c, images, cols=1, rows=2, left=left_margin, bottom=bottom_margin, usable_w=usable_w, usable_h=usable_h)
        elif layout == PageLayout.FOUR_UP:
            self._draw_grid_layout(c, images, cols=2, rows=2, left=left_margin, bottom=bottom_margin, usable_w=usable_w, usable_h=usable_h)
        else:
            self._draw_grid_layout(c, images, cols=1, rows=1, left=left_margin, bottom=bottom_margin, usable_w=usable_w, usable_h=usable_h)

        c.save()
        return buf.getvalue()

    @staticmethod
    def _draw_image_fit(
        c: canvas.Canvas,
        pil_img: Image.Image,
        box_x: float,
        box_y: float,
        box_w: float,
        box_h: float,
    ) -> None:
        img_w, img_h = pil_img.size
        if img_w <= 0 or img_h <= 0:
            return
        scale = min(box_w / float(img_w), box_h / float(img_h))
        draw_w = img_w * scale
        draw_h = img_h * scale
        x = box_x + (box_w - draw_w) / 2.0
        y = box_y + (box_h - draw_h) / 2.0

        img_buf = io.BytesIO()
        pil_img.save(img_buf, format="PNG", optimize=True)
        img_buf.seek(0)
        c.drawImage(ImageReader(img_buf), x, y, width=draw_w, height=draw_h, preserveAspectRatio=True)

    def _draw_id_card_layout(
        self,
        c: canvas.Canvas,
        images: List[Image.Image],
        left: float,
        bottom: float,
        usable_w: float,
        usable_h: float,
    ) -> None:
        """Place Front and Back ID card images centered on a single A4 page with cut guides."""
        card_max_w = min(usable_w * 0.85, 130 * mm)
        card_max_h = min((usable_h - 20 * mm) / 2.0, 85 * mm)
        center_x = left + (usable_w - card_max_w) / 2.0

        for idx in range(0, len(images), 2):
            front = images[idx]
            top_y = bottom + usable_h * 0.54
            self._draw_image_fit(c, front, center_x, top_y, card_max_w, card_max_h)

            if idx + 1 < len(images):
                back = images[idx + 1]
                bot_y = bottom + usable_h * 0.14
                self._draw_image_fit(c, back, center_x, bot_y, card_max_w, card_max_h)

            c.showPage()

    def _draw_grid_layout(
        self,
        c: canvas.Canvas,
        images: List[Image.Image],
        *,
        cols: int,
        rows: int,
        left: float,
        bottom: float,
        usable_w: float,
        usable_h: float,
    ) -> None:
        per_page = cols * rows
        gap = 6 * mm if per_page > 1 else 0.0
        cell_w = (usable_w - gap * (cols - 1)) / cols
        cell_h = (usable_h - gap * (rows - 1)) / rows

        for start in range(0, len(images), per_page):
            chunk = images[start : start + per_page]
            for idx, img in enumerate(chunk):
                col = idx % cols
                row = idx // cols
                x = left + col * (cell_w + gap)
                y = bottom + (rows - 1 - row) * (cell_h + gap)
                self._draw_image_fit(c, img, x, y, cell_w, cell_h)
            c.showPage()
