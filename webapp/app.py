"""
MarkItDown Web UI
=================

A simple, self-hostable web interface around Microsoft's MarkItDown library.
Upload files (PDF, Word, Excel, PowerPoint, HTML, images, audio, ...) and get
Markdown back, with live preview, copy, and download.

Run locally:
    uvicorn app:app --reload --port 8000

Then open http://localhost:8000
"""

from __future__ import annotations

import io
import os
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from markitdown import MarkItDown, StreamInfo

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

# Reject uploads larger than this (in bytes). Default 100 MB.
MAX_UPLOAD_BYTES = int(os.environ.get("MARKITDOWN_MAX_UPLOAD_MB", "100")) * 1024 * 1024

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="MarkItDown Web UI", version="1.0.0")


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    """Serve the single-page UI."""
    return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/convert")
async def convert(
    files: List[UploadFile] = File(...),
    keep_data_uris: bool = Form(False),
    use_plugins: bool = Form(False),
) -> JSONResponse:
    """
    Convert one or more uploaded files to Markdown.

    Returns a JSON list, one entry per file:
        { "filename", "ok", "markdown", "title", "error" }
    """
    md = MarkItDown(enable_plugins=use_plugins)
    results = []

    for upload in files:
        entry = {
            "filename": upload.filename,
            "ok": False,
            "markdown": "",
            "title": None,
            "error": None,
        }
        try:
            data = await upload.read()
            if len(data) > MAX_UPLOAD_BYTES:
                raise ValueError(
                    f"File is too large (limit is "
                    f"{MAX_UPLOAD_BYTES // (1024 * 1024)} MB)."
                )

            extension = Path(upload.filename or "").suffix or None
            stream_info = StreamInfo(
                extension=extension,
                mimetype=upload.content_type or None,
                filename=upload.filename or None,
            )

            result = md.convert_stream(
                io.BytesIO(data),
                stream_info=stream_info,
                keep_data_uris=keep_data_uris,
            )
            entry["ok"] = True
            entry["markdown"] = result.markdown
            entry["title"] = getattr(result, "title", None)
        except Exception as exc:  # noqa: BLE001 - surface any converter error to UI
            entry["error"] = f"{type(exc).__name__}: {exc}"
        finally:
            await upload.close()

        results.append(entry)

    return JSONResponse({"results": results})


# Serve any future static assets (favicon, etc.) under /static
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
