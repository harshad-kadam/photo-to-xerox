from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import List

import numpy as np
from PIL import Image

from app.core.config import Settings
from app.domain.enums import OutputFormat, PageLayout
from app.domain.schemas import PreviewMetrics, PreviewResponse, ProcessingOptions
from app.repositories.ephemeral_store import InMemoryDocument
from app.services.image_processor import ProcessedImageResult, XeroxImageProcessor
from app.services.pdf_service import PdfService


@dataclass(frozen=True)
class ExportArtifact:
    """In-memory export payload returned to the client."""

    data: bytes
    media_type: str
    filename: str
    metrics: PreviewMetrics


class XeroxService:
    """Application service orchestrating document decoding, Xerox processing, and PDF export."""

    def __init__(
        self,
        *,
        image_processor: XeroxImageProcessor,
        pdf_service: PdfService,
        settings: Settings,
    ) -> None:
        self.image_processor = image_processor
        self.pdf_service = pdf_service
        self.settings = settings

    def _extract_bgr_pages(self, doc: InMemoryDocument) -> List[np.ndarray]:
        if doc.detected_mime == "application/pdf":
            return self.pdf_service.rasterize_pdf(
                doc.content,
                dpi=self.settings.pdf_render_dpi,
                max_pages=self.settings.max_pdf_pages,
            )
        return [self.image_processor.decode_image(doc.content)]

    def generate_preview(self, doc: InMemoryDocument, options: ProcessingOptions) -> PreviewResponse:
        """Process the first page of a document and return before/after base64 previews."""
        pages = self._extract_bgr_pages(doc)
        first_page = pages[0]
        result = self.image_processor.process(first_page, options)

        before_png = self.image_processor.encode_bgr_to_png(first_page)
        before_b64 = base64.b64encode(before_png).decode("ascii")
        after_b64 = base64.b64encode(result.png_bytes).decode("ascii")

        warnings: List[str] = []
        if len(pages) > 1:
            warnings.append(f"Preview shows page 1 of {len(pages)}. Export includes all {len(pages)} pages.")

        metrics = PreviewMetrics(
            page_count=len(pages),
            detected_skew_angle=result.detected_skew_angle,
            shadows_removed=result.shadows_removed,
            document_cropped=result.document_cropped,
            estimated_ink_saved_percent=result.estimated_ink_saved_percent,
            output_size_bytes=len(result.png_bytes),
            warnings=warnings,
        )
        return PreviewResponse(
            before_image_base64=f"data:image/png;base64,{before_b64}",
            after_image_base64=f"data:image/png;base64,{after_b64}",
            metrics=metrics,
        )

    def convert_document(self, doc: InMemoryDocument, options: ProcessingOptions) -> ExportArtifact:
        """Convert a single image or multi-page PDF into print-ready PDF or PNG."""
        pages = self._extract_bgr_pages(doc)
        processed: List[ProcessedImageResult] = [
            self.image_processor.process(page, options) for page in pages
        ]

        avg_ink_saved = round(
            sum(item.estimated_ink_saved_percent for item in processed) / len(processed),
            1,
        )
        stem = doc.safe_filename.rsplit(".", 1)[0]

        if options.output_format == OutputFormat.PNG and len(processed) == 1:
            output_bytes = processed[0].png_bytes
            media_type = "image/png"
            out_name = f"{stem}_xerox.png"
        else:
            pil_images: List[Image.Image] = [item.pil_image for item in processed]
            output_bytes = self.pdf_service.build_print_pdf(
                pil_images,
                layout=options.page_layout,
                hole_punch_margin=options.hole_punch_margin,
            )
            media_type = "application/pdf"
            out_name = f"{stem}_xerox_a4.pdf"

        metrics = PreviewMetrics(
            page_count=len(processed),
            detected_skew_angle=processed[0].detected_skew_angle,
            shadows_removed=any(item.shadows_removed for item in processed),
            document_cropped=any(item.document_cropped for item in processed),
            estimated_ink_saved_percent=avg_ink_saved,
            output_size_bytes=len(output_bytes),
        )
        return ExportArtifact(
            data=output_bytes,
            media_type=media_type,
            filename=out_name,
            metrics=metrics,
        )

    def build_id_card_2in1(
        self,
        front_doc: InMemoryDocument,
        back_doc: InMemoryDocument,
        options: ProcessingOptions,
    ) -> ExportArtifact:
        """Process front and back ID card photos and compose onto a single A4 page."""
        front_bgr = self.image_processor.decode_image(front_doc.content)
        back_bgr = self.image_processor.decode_image(back_doc.content)

        front_res = self.image_processor.process(front_bgr, options)
        back_res = self.image_processor.process(back_bgr, options)

        pdf_bytes = self.pdf_service.build_print_pdf(
            [front_res.pil_image, back_res.pil_image],
            layout=PageLayout.ID_CARD_2IN1,
            hole_punch_margin=options.hole_punch_margin,
        )
        avg_ink_saved = round(
            (front_res.estimated_ink_saved_percent + back_res.estimated_ink_saved_percent) / 2.0,
            1,
        )
        metrics = PreviewMetrics(
            page_count=2,
            detected_skew_angle=front_res.detected_skew_angle,
            shadows_removed=front_res.shadows_removed or back_res.shadows_removed,
            document_cropped=front_res.document_cropped or back_res.document_cropped,
            estimated_ink_saved_percent=avg_ink_saved,
            output_size_bytes=len(pdf_bytes),
        )
        return ExportArtifact(
            data=pdf_bytes,
            media_type="application/pdf",
            filename="id_card_2in1_xerox_a4.pdf",
            metrics=metrics,
        )

    def build_binder_pdf(
        self,
        docs: List[InMemoryDocument],
        options: ProcessingOptions,
    ) -> ExportArtifact:
        """Process multiple images/PDFs into a single print-ready A4 Xerox PDF binder."""
        all_processed: List[ProcessedImageResult] = []
        for doc in docs:
            for page in self._extract_bgr_pages(doc):
                all_processed.append(self.image_processor.process(page, options))

        pdf_bytes = self.pdf_service.build_print_pdf(
            [item.pil_image for item in all_processed],
            layout=options.page_layout,
            hole_punch_margin=options.hole_punch_margin,
        )
        avg_ink_saved = round(
            sum(item.estimated_ink_saved_percent for item in all_processed) / len(all_processed),
            1,
        )
        metrics = PreviewMetrics(
            page_count=len(all_processed),
            detected_skew_angle=all_processed[0].detected_skew_angle,
            shadows_removed=any(item.shadows_removed for item in all_processed),
            document_cropped=any(item.document_cropped for item in all_processed),
            estimated_ink_saved_percent=avg_ink_saved,
            output_size_bytes=len(pdf_bytes),
        )
        return ExportArtifact(
            data=pdf_bytes,
            media_type="application/pdf",
            filename="xerox_binder_a4.pdf",
            metrics=metrics,
        )
