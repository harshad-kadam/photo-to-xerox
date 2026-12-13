from __future__ import annotations

from enum import Enum


class InkMode(str, Enum):
    """Xerox ink and toner optimization profiles."""

    INK_SAVER = "ink_saver"
    STANDARD = "standard"
    HIGH_CONTRAST = "high_contrast"
    GRAYSCALE_PHOTO = "grayscale_photo"


class PageLayout(str, Enum):
    """Print layout templates."""

    A4_SINGLE = "a4_single"
    ID_CARD_2IN1 = "id_card_2in1"
    TWO_UP = "two_up"
    FOUR_UP = "four_up"


class OutputFormat(str, Enum):
    """Supported export formats."""

    PDF = "pdf"
    PNG = "png"


class TabMode(str, Enum):
    """Primary UI workflow modes."""

    CONVERT = "convert"
    ID_CARD = "id_card"
    BINDER = "binder"
    NOTE_CLEANER = "note_cleaner"
