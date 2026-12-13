from __future__ import annotations

import json
from typing import List

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile

from app.api.dependencies import enforce_rate_limit, get_xerox_service
from app.core.config import Settings, get_settings
from app.core.exceptions import ValidationError
from app.domain.schemas import PreviewResponse, ProcessingOptions
from app.repositories.ephemeral_store import InMemoryDocument, read_validated_upload
from app.services.xerox_service import XeroxService

router = APIRouter(
    prefix="/api/v1/xerox",
    tags=["Xerox Conversion"],
    dependencies=[Depends(enforce_rate_limit)],
)


def _parse_options(options_json: str) -> ProcessingOptions:
    """Parse and validate JSON-encoded ProcessingOptions from multipart form field."""
    try:
        raw = json.loads(options_json) if options_json.strip() else {}
    except json.JSONDecodeError as exc:
        raise ValidationError("Invalid JSON in 'options' field.") from exc
    try:
        return ProcessingOptions.model_validate(raw)
    except Exception as exc:
        raise ValidationError("Invalid processing options provided.") from exc


@router.post(
    "/preview",
    response_model=PreviewResponse,
    summary="Generate before/after Xerox preview",
)
async def preview_document(
    file: UploadFile = File(...),
    options: str = Form(default="{}"),
    settings: Settings = Depends(get_settings),
    service: XeroxService = Depends(get_xerox_service),
) -> PreviewResponse:
    """Process first page in memory and return before/after base64 previews + metrics."""
    parsed_options = _parse_options(options)
    doc = await read_validated_upload(file, max_bytes=settings.max_upload_bytes, allow_pdf=True)
    return service.generate_preview(doc, parsed_options)


@router.post(
    "/convert",
    summary="Convert photo or PDF to print-ready B&W Xerox PDF/PNG",
)
async def convert_document(
    file: UploadFile = File(...),
    options: str = Form(default="{}"),
    settings: Settings = Depends(get_settings),
    service: XeroxService = Depends(get_xerox_service),
) -> Response:
    """Convert an uploaded image or PDF into a print-ready B&W Xerox file."""
    parsed_options = _parse_options(options)
    doc = await read_validated_upload(file, max_bytes=settings.max_upload_bytes, allow_pdf=True)
    artifact = service.convert_document(doc, parsed_options)
    return Response(
        content=artifact.data,
        media_type=artifact.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{artifact.filename}"',
            "X-Ink-Saved-Percent": str(artifact.metrics.estimated_ink_saved_percent),
            "X-Page-Count": str(artifact.metrics.page_count),
        },
    )


@router.post(
    "/id-card",
    summary="Combine Front & Back ID card photos onto one A4 Xerox page",
)
async def convert_id_card_2in1(
    front: UploadFile = File(...),
    back: UploadFile = File(...),
    options: str = Form(default="{}"),
    settings: Settings = Depends(get_settings),
    service: XeroxService = Depends(get_xerox_service),
) -> Response:
    """Process front and back ID card images and arrange them 2-in-1 on A4."""
    parsed_options = _parse_options(options)
    front_doc = await read_validated_upload(front, max_bytes=settings.max_upload_bytes, allow_pdf=False)
    back_doc = await read_validated_upload(back, max_bytes=settings.max_upload_bytes, allow_pdf=False)
    artifact = service.build_id_card_2in1(front_doc, back_doc, parsed_options)
    return Response(
        content=artifact.data,
        media_type=artifact.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{artifact.filename}"',
            "X-Ink-Saved-Percent": str(artifact.metrics.estimated_ink_saved_percent),
            "X-Page-Count": str(artifact.metrics.page_count),
        },
    )


@router.post(
    "/binder",
    summary="Bind multiple photos/PDFs into a single B&W A4 Xerox PDF",
)
async def convert_binder_pdf(
    files: List[UploadFile] = File(...),
    options: str = Form(default="{}"),
    settings: Settings = Depends(get_settings),
    service: XeroxService = Depends(get_xerox_service),
) -> Response:
    """Process multiple uploaded photos or PDFs into one print-ready A4 PDF."""
    if not files:
        raise ValidationError("At least one file is required for the PDF binder.")
    if len(files) > settings.max_batch_files:
        raise ValidationError(
            f"Batch exceeds maximum allowed limit of {settings.max_batch_files} files."
        )

    parsed_options = _parse_options(options)
    docs: List[InMemoryDocument] = []
    for upload in files:
        docs.append(
            await read_validated_upload(upload, max_bytes=settings.max_upload_bytes, allow_pdf=True)
        )

    artifact = service.build_binder_pdf(docs, parsed_options)
    return Response(
        content=artifact.data,
        media_type=artifact.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{artifact.filename}"',
            "X-Ink-Saved-Percent": str(artifact.metrics.estimated_ink_saved_percent),
            "X-Page-Count": str(artifact.metrics.page_count),
        },
    )
