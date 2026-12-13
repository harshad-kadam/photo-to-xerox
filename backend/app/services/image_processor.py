from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageOps

from app.core.exceptions import ProcessingError
from app.domain.enums import InkMode
from app.domain.schemas import CropBox, ProcessingOptions


@dataclass(frozen=True)
class ProcessedImageResult:
    """Processed B&W/grayscale image along with diagnostic telemetry."""

    pil_image: Image.Image
    png_bytes: bytes
    detected_skew_angle: float
    shadows_removed: bool
    document_cropped: bool
    estimated_ink_saved_percent: float


class XeroxImageProcessor:
    """Local OpenCV + Pillow pipeline converting mobile photos into crisp B&W Xerox prints."""

    MAX_WORKING_DIMENSION = 2400

    def decode_image(self, raw_bytes: bytes) -> np.ndarray:
        """Decode image bytes with EXIF orientation correction into BGR numpy array."""
        try:
            with Image.open(io.BytesIO(raw_bytes)) as img:
                transposed = ImageOps.exif_transpose(img)
                rgb = transposed.convert("RGB")
                # Guard against decompression bombs while keeping print sharpness
                w, h = rgb.size
                max_dim = max(w, h)
                if max_dim > self.MAX_WORKING_DIMENSION:
                    scale = self.MAX_WORKING_DIMENSION / float(max_dim)
                    rgb = rgb.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
                arr = np.array(rgb)
                return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        except Exception as exc:
            raise ProcessingError("Unable to decode uploaded image file.") from exc

    def process(self, bgr_image: np.ndarray, options: ProcessingOptions) -> ProcessedImageResult:
        """Run the full Xerox enhancement pipeline on a BGR image."""
        if bgr_image is None or bgr_image.size == 0:
            raise ProcessingError("Image buffer is empty.")

        working = bgr_image.copy()

        # 1. Manual rotation & normalized crop
        working = self._apply_rotation(working, options.rotation_degrees)
        if options.crop is not None:
            working = self._apply_crop(working, options.crop)

        original_gray = cv2.cvtColor(working, cv2.COLOR_BGR2GRAY)

        # 2. Automatic document boundary detection & perspective warp
        document_cropped = False
        detected_angle = 0.0
        if options.auto_document_detect:
            warped, did_crop = self._detect_and_warp_document(working)
            if did_crop:
                working = warped
                document_cropped = True

        # 3. Perspective / tilt deskew
        if options.perspective_deskew and not document_cropped:
            working, detected_angle = self._deskew_small_angle(working)

        gray = cv2.cvtColor(working, cv2.COLOR_BGR2GRAY)

        # 4. Shadow & crease removal via illumination normalization
        shadows_removed = False
        if options.shadow_crease_remover:
            gray = self._remove_shadows(gray)
            shadows_removed = True

        # 5. Anti-blur & sharpen
        if options.anti_blur_sharpen:
            gray = self._sharpen(gray)

        # 6. Brightness & contrast adjustments
        if options.contrast_boost != 1.0 or options.brightness_offset != 0:
            gray = cv2.convertScaleAbs(
                gray,
                alpha=options.contrast_boost,
                beta=options.brightness_offset,
            )

        # 7. Xerox Ink & Toner Optimization
        final_gray = self._apply_ink_mode(
            gray,
            ink_mode=options.ink_mode,
            pure_white_background=options.pure_white_background,
        )

        ink_saved = self._estimate_ink_savings(original_gray, final_gray)
        pil_out = Image.fromarray(final_gray, mode="L")
        buf = io.BytesIO()
        pil_out.save(buf, format="PNG", optimize=True)

        return ProcessedImageResult(
            pil_image=pil_out,
            png_bytes=buf.getvalue(),
            detected_skew_angle=round(detected_angle, 2),
            shadows_removed=shadows_removed,
            document_cropped=document_cropped,
            estimated_ink_saved_percent=ink_saved,
        )

    @staticmethod
    def encode_bgr_to_png(bgr_image: np.ndarray, max_preview_dim: int = 1200) -> bytes:
        """Encode a BGR image to PNG bytes, resized cleanly for UI preview."""
        h, w = bgr_image.shape[:2]
        if max(h, w) > max_preview_dim:
            scale = max_preview_dim / float(max(h, w))
            bgr_image = cv2.resize(
                bgr_image,
                (max(1, int(w * scale)), max(1, int(h * scale))),
                interpolation=cv2.INTER_AREA,
            )
        rgb = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    @staticmethod
    def _apply_rotation(image: np.ndarray, degrees: int) -> np.ndarray:
        if degrees == 90:
            return cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
        if degrees == 180:
            return cv2.rotate(image, cv2.ROTATE_180)
        if degrees == 270:
            return cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)
        return image

    @staticmethod
    def _apply_crop(image: np.ndarray, crop: CropBox) -> np.ndarray:
        h, w = image.shape[:2]
        x1 = max(0, min(w - 1, int(crop.x * w)))
        y1 = max(0, min(h - 1, int(crop.y * h)))
        x2 = max(x1 + 1, min(w, int((crop.x + crop.width) * w)))
        y2 = max(y1 + 1, min(h, int((crop.y + crop.height) * h)))
        return image[y1:y2, x1:x2]

    def _detect_and_warp_document(self, image: np.ndarray) -> Tuple[np.ndarray, bool]:
        """Find largest 4-corner document contour and apply perspective transform."""
        h, w = image.shape[:2]
        image_area = float(h * w)
        if image_area < 10000:
            return image, False

        scale = 800.0 / max(h, w) if max(h, w) > 800 else 1.0
        small = cv2.resize(image, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edged = cv2.Canny(blurred, 50, 150)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        edged = cv2.dilate(edged, kernel, iterations=1)

        contours, _ = cv2.findContours(edged, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]

        small_area = small.shape[0] * small.shape[1]
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 0.25 * small_area or area > 0.96 * small_area:
                continue
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
            if len(approx) == 4:
                pts = approx.reshape(4, 2).astype(np.float32) / scale
                return self._four_point_transform(image, pts), True

        return image, False

    @staticmethod
    def _order_points(pts: np.ndarray) -> np.ndarray:
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]
        return rect

    def _four_point_transform(self, image: np.ndarray, pts: np.ndarray) -> np.ndarray:
        rect = self._order_points(pts)
        (tl, tr, br, bl) = rect

        width_a = np.linalg.norm(br - bl)
        width_b = np.linalg.norm(tr - tl)
        max_w = max(1, int(max(width_a, width_b)))

        height_a = np.linalg.norm(tr - br)
        height_b = np.linalg.norm(tl - bl)
        max_h = max(1, int(max(height_a, height_b)))

        dst = np.array(
            [[0, 0], [max_w - 1, 0], [max_w - 1, max_h - 1], [0, max_h - 1]],
            dtype="float32",
        )
        matrix = cv2.getPerspectiveTransform(rect, dst)
        return cv2.warpPerspective(image, matrix, (max_w, max_h), flags=cv2.INTER_CUBIC)

    @staticmethod
    def _deskew_small_angle(image: np.ndarray) -> Tuple[np.ndarray, float]:
        """Correct small tilt angles (-15 to +15 degrees) using text/edge orientation."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        inv = cv2.bitwise_not(gray)
        thresh = cv2.threshold(inv, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
        coords = np.column_stack(np.where(thresh > 0))
        if len(coords) < 200:
            return image, 0.0

        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        if abs(angle) < 0.4 or abs(angle) > 15.0:
            return image, 0.0

        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(
            image,
            matrix,
            (w, h),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE,
        )
        return rotated, float(angle)

    @staticmethod
    def _remove_shadows(gray: np.ndarray) -> np.ndarray:
        """Divide image by estimated smooth background to remove shadows and folds."""
        dilated = cv2.dilate(gray, np.ones((7, 7), np.uint8))
        bg = cv2.medianBlur(dilated, 21)
        diff = 255 - cv2.absdiff(gray, bg)
        norm = cv2.normalize(diff, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX)
        return norm.astype(np.uint8)

    @staticmethod
    def _sharpen(gray: np.ndarray) -> np.ndarray:
        """Apply unsharp masking for crisp text edges."""
        blurred = cv2.GaussianBlur(gray, (0, 0), sigmaX=1.5)
        sharpened = cv2.addWeighted(gray, 1.45, blurred, -0.45, 0)
        return np.clip(sharpened, 0, 255).astype(np.uint8)

    @staticmethod
    def _apply_ink_mode(
        gray: np.ndarray,
        *,
        ink_mode: InkMode,
        pure_white_background: bool,
    ) -> np.ndarray:
        if ink_mode == InkMode.GRAYSCALE_PHOTO:
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)
            if pure_white_background:
                enhanced = np.where(enhanced > 218, 255, enhanced).astype(np.uint8)
            return enhanced

        if ink_mode == InkMode.INK_SAVER:
            binary = cv2.adaptiveThreshold(
                gray,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                25,
                16,
            )
            # Slightly thin dark strokes to conserve toner
            kernel = np.ones((2, 2), np.uint8)
            binary = cv2.dilate(binary, kernel, iterations=1)
            return binary

        if ink_mode == InkMode.HIGH_CONTRAST:
            clahe = cv2.createCLAHE(clipLimit=3.2, tileGridSize=(8, 8))
            boosted = clahe.apply(gray)
            binary = cv2.adaptiveThreshold(
                boosted,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                21,
                9,
            )
            # Slightly thicken pen/pencil strokes
            kernel = np.ones((2, 2), np.uint8)
            return cv2.erode(binary, kernel, iterations=1)

        # InkMode.STANDARD
        binary = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            25,
            11,
        )
        if not pure_white_background:
            # Blend slightly with cleaned grayscale for softer edges
            return cv2.addWeighted(binary, 0.85, gray, 0.15, 0)
        return binary

    @staticmethod
    def _estimate_ink_savings(original_gray: np.ndarray, final_gray: np.ndarray) -> float:
        """Estimate % reduction in dark pixel density compared to raw grayscale print."""
        orig_ink = float(np.mean(255.0 - original_gray))
        final_ink = float(np.mean(255.0 - final_gray))
        if orig_ink <= 1.0:
            return 0.0
        saved = ((orig_ink - final_ink) / orig_ink) * 100.0
        return round(max(0.0, min(99.0, saved)), 1)
