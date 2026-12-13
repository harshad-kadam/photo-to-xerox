from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.domain.enums import InkMode, OutputFormat, PageLayout


class CropBox(BaseModel):
    """Normalized crop coordinates in [0.0, 1.0] relative to image dimensions."""

    x: float = Field(default=0.0, ge=0.0, lt=1.0)
    y: float = Field(default=0.0, ge=0.0, lt=1.0)
    width: float = Field(default=1.0, gt=0.0, le=1.0)
    height: float = Field(default=1.0, gt=0.0, le=1.0)

    @field_validator("width")
    @classmethod
    def validate_width(cls, value: float, info) -> float:
        x = info.data.get("x", 0.0)
        if x + value > 1.0001:
            raise ValueError("Crop box x + width cannot exceed 1.0")
        return value

    @field_validator("height")
    @classmethod
    def validate_height(cls, value: float, info) -> float:
        y = info.data.get("y", 0.0)
        if y + value > 1.0001:
            raise ValueError("Crop box y + height cannot exceed 1.0")
        return value


class ProcessingOptions(BaseModel):
    """User-configurable Xerox processing and layout options."""

    auto_document_detect: bool = Field(default=True)
    pure_white_background: bool = Field(default=True)
    perspective_deskew: bool = Field(default=True)
    anti_blur_sharpen: bool = Field(default=True)
    shadow_crease_remover: bool = Field(default=True)
    ink_mode: InkMode = Field(default=InkMode.STANDARD)
    contrast_boost: float = Field(default=1.0, ge=0.5, le=2.0)
    brightness_offset: int = Field(default=0, ge=-50, le=50)
    rotation_degrees: int = Field(default=0)
    page_layout: PageLayout = Field(default=PageLayout.A4_SINGLE)
    hole_punch_margin: bool = Field(default=False)
    output_format: OutputFormat = Field(default=OutputFormat.PDF)
    crop: Optional[CropBox] = Field(default=None)

    @field_validator("rotation_degrees")
    @classmethod
    def validate_rotation(cls, value: int) -> int:
        normalized = value % 360
        if normalized not in {0, 90, 180, 270}:
            raise ValueError("rotation_degrees must be a multiple of 90 (0, 90, 180, 270)")
        return normalized


class PreviewMetrics(BaseModel):
    """Diagnostics and ink-saving metrics returned with preview responses."""

    page_count: int = Field(ge=1)
    detected_skew_angle: float = Field(default=0.0)
    shadows_removed: bool = Field(default=False)
    document_cropped: bool = Field(default=False)
    estimated_ink_saved_percent: float = Field(ge=0.0, le=99.0)
    output_size_bytes: int = Field(ge=1)
    warnings: List[str] = Field(default_factory=list)


class PreviewResponse(BaseModel):
    """JSON response containing base64 before/after previews and metrics."""

    before_image_base64: str
    after_image_base64: str
    metrics: PreviewMetrics


class HealthResponse(BaseModel):
    """Service health check payload."""

    status: str
    app_name: str
    environment: str
    rate_limiter_backend: str
    zero_retention_mode: bool = True
