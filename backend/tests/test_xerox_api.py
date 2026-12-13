from __future__ import annotations

import json

import fitz
from fastapi.testclient import TestClient

from tests.conftest import make_sample_jpeg_bytes, make_sample_pdf_bytes, make_sample_png_bytes


def test_preview_image_endpoint(client: TestClient) -> None:
    png_bytes = make_sample_png_bytes()
    response = client.post(
        "/api/v1/xerox/preview",
        files={"file": ("note.png", png_bytes, "image/png")},
        data={"options": json.dumps({"ink_mode": "ink_saver"})},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["before_image_base64"].startswith("data:image/png;base64,")
    assert payload["after_image_base64"].startswith("data:image/png;base64,")
    assert payload["metrics"]["page_count"] == 1
    assert payload["metrics"]["shadows_removed"] is True


def test_convert_pdf_to_xerox_pdf(client: TestClient) -> None:
    pdf_bytes = make_sample_pdf_bytes(num_pages=2)
    response = client.post(
        "/api/v1/xerox/convert",
        files={"file": ("../../evil_path/my_doc.pdf", pdf_bytes, "application/pdf")},
        data={"options": json.dumps({"page_layout": "two_up", "output_format": "pdf"})},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert 'filename="my_doc_xerox_a4.pdf"' in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF-")

    with fitz.open(stream=response.content, filetype="pdf") as out_doc:
        assert out_doc.page_count == 1  # 2 pages arranged 2-up on 1 A4 sheet


def test_convert_single_image_to_png(client: TestClient) -> None:
    jpg_bytes = make_sample_jpeg_bytes()
    response = client.post(
        "/api/v1/xerox/convert",
        files={"file": ("photo.jpg", jpg_bytes, "image/jpeg")},
        data={"options": json.dumps({"output_format": "png"})},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(b"\x89PNG\r\n\x1a\n")


def test_id_card_2in1_endpoint(client: TestClient) -> None:
    front = make_sample_jpeg_bytes()
    back = make_sample_png_bytes()
    response = client.post(
        "/api/v1/xerox/id-card",
        files={
            "front": ("front.jpg", front, "image/jpeg"),
            "back": ("back.png", back, "image/png"),
        },
        data={"options": json.dumps({"ink_mode": "grayscale_photo"})},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    with fitz.open(stream=response.content, filetype="pdf") as out_doc:
        assert out_doc.page_count == 1


def test_binder_endpoint(client: TestClient) -> None:
    files = [
        ("files", ("page1.jpg", make_sample_jpeg_bytes(), "image/jpeg")),
        ("files", ("page2.png", make_sample_png_bytes(), "image/png")),
    ]
    response = client.post(
        "/api/v1/xerox/binder",
        files=files,
        data={"options": json.dumps({"hole_punch_margin": True})},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    with fitz.open(stream=response.content, filetype="pdf") as out_doc:
        assert out_doc.page_count == 2
