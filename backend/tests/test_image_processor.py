from __future__ import annotations

import pytest

from app.domain.enums import InkMode
from app.domain.schemas import CropBox, ProcessingOptions
from app.services.image_processor import XeroxImageProcessor
from tests.conftest import make_sample_png_bytes


@pytest.mark.parametrize(
    "ink_mode",
    [
        InkMode.INK_SAVER,
        InkMode.STANDARD,
        InkMode.HIGH_CONTRAST,
        InkMode.GRAYSCALE_PHOTO,
    ],
)
def test_image_processor_all_ink_modes(ink_mode: InkMode) -> None:
    processor = XeroxImageProcessor()
    bgr = processor.decode_image(make_sample_png_bytes(500, 400))
    options = ProcessingOptions(ink_mode=ink_mode)

    result = processor.process(bgr, options)

    assert len(result.png_bytes) > 0
    assert result.pil_image.mode == "L"
    assert result.shadows_removed is True
    assert 0.0 <= result.estimated_ink_saved_percent <= 99.0


def test_image_processor_rotation_and_crop() -> None:
    processor = XeroxImageProcessor()
    bgr = processor.decode_image(make_sample_png_bytes(400, 200))
    options = ProcessingOptions(
        auto_document_detect=False,
        perspective_deskew=False,
        rotation_degrees=90,
        crop=CropBox(x=0.1, y=0.1, width=0.5, height=0.5),
    )

    result = processor.process(bgr, options)
    # 400x200 rotated 90 deg -> 200x400, then 50% crop -> 100x200
    assert result.pil_image.size == (100, 200)
