# XeroxPrep AI / SmartXerox

A production-grade, **zero-retention** web application that converts mobile document photos and PDFs into crisp, ink-optimized Black & White A4 Xerox prints.

## Key Features
- **100% Zero-Retention Privacy**: All uploaded photos and PDFs are processed strictly in memory—no documents, filenames, or personal data are ever stored on disk or in a database.
- **Xerox Image Enhancement Engine (OpenCV + Pillow)**:
  - Automatic 4-corner document detection & perspective warp
  - Small-angle tilt deskewing
  - Shadow & crease removal via illumination normalization
  - Anti-blur unsharp masking
  - 4 Ink & Toner Optimization profiles: `ink_saver`, `standard`, `high_contrast`, and `grayscale_photo`
- **Print-Ready A4 PDF Composer (PyMuPDF + ReportLab)**:
  - `A4 Single Page`, `2-in-1 ID Card (Front + Back)`, `2-up`, `4-up`, and `Hole-Punch Margin Safe`
  - Multi-Photo to PDF Binder with page reordering
- **Production Hardening**:
  - Magic-byte file validation (JPEG, PNG, WebP, PDF) & filename sanitization
  - Sliding-window rate limiting (Redis in production with automatic in-memory fallback)
  - Structured JSON logging with `X-Request-ID` correlation & `/health` endpoint
  - Centralized exception handling (never exposes raw stack traces)
  - Hardened security headers (`CSP`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`)
- **Multi-Language UI**: English, हिन्दी (Hindi), and मराठी (Marathi).

---

## Architecture
```
backend/app/
├── api/routes/        # FastAPI controllers (health, xerox endpoints)
├── core/              # Settings (.env), JSON logging, rate limiter, middleware, error handlers
├── domain/            # Enums & Pydantic v2 validation schemas
├── repositories/      # Ephemeral in-memory upload validation & magic-byte inspection
└── services/          # OpenCV image processor, PyMuPDF/ReportLab PDF builder, XeroxService
frontend/src/          # React + TypeScript + Tailwind CSS SPA
```

---

## Quick Start (Docker Compose)
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Build and start the app + Redis:
   ```bash
   docker compose up --build
   ```
3. Open `http://localhost:8000` in your browser.

---

## Local Development Setup
### Backend
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=backend uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## Running Tests
```bash
PYTHONPATH=backend pytest -v
```
