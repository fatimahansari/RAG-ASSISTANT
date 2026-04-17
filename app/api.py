"""HTTP API for the RAG app."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.ask import ask
from app.config import (
    CHROMA_PATH,
    FRONTEND_ORIGINS,
    GROQ_API_KEY,
    UPLOAD_MAX_MB,
    chroma_path_is_likely_ephemeral,
)
from app.ingest import ingest_files

app = FastAPI(title="RAG API", version="1.0.0")

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_UPLOAD_SUFFIXES = frozenset({".txt", ".pdf"})
MAX_UPLOAD_BYTES = UPLOAD_MAX_MB * 1024 * 1024

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS or ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskBody(BaseModel):
    question: str = Field(..., min_length=1)


@app.get("/api/health")
def health():
    chroma_dir = Path(CHROMA_PATH)
    chroma_dir.mkdir(parents=True, exist_ok=True)
    writable_probe = chroma_dir / ".write_probe"
    persistent_storage_ok = True
    warnings: list[str] = []
    try:
        writable_probe.write_text("ok", encoding="utf-8")
        writable_probe.unlink(missing_ok=True)
    except Exception:
        persistent_storage_ok = False
        warnings.append(f"CHROMA_PATH is not writable: {CHROMA_PATH}")

    if chroma_path_is_likely_ephemeral(CHROMA_PATH):
        warnings.append(
            "CHROMA_PATH looks ephemeral (temp directory). Use a mounted persistent disk in deployment."
        )

    if not GROQ_API_KEY:
        warnings.append("GROQ_API_KEY is not configured.")

    return {
        "status": "ok" if persistent_storage_ok else "degraded",
        "config": {
            "groq_api_key_configured": bool(GROQ_API_KEY),
            "chroma_path": CHROMA_PATH,
            "persistent_storage_ok": persistent_storage_ok,
            "upload_max_mb": UPLOAD_MAX_MB,
            "allowed_origins": FRONTEND_ORIGINS or ["*"],
        },
        "warnings": warnings,
    }


@app.post("/api/ask")
def api_ask(body: AskBody):
    try:
        answer = ask(body.question.strip())
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/api/upload")
async def api_upload(files: Annotated[list[UploadFile], File()]):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    saved: list[str] = []
    try:
        for upload in files:
            name = Path(upload.filename or "upload.txt").name
            suffix = Path(name).suffix.lower()
            if suffix not in ALLOWED_UPLOAD_SUFFIXES:
                raise HTTPException(
                    status_code=400,
                    detail=f"Only .txt or .pdf files are allowed: {name}",
                )
            unique = f"{uuid.uuid4().hex}_{name}"
            dest = UPLOAD_DIR / unique
            written = 0
            with dest.open("wb") as f:
                while True:
                    chunk = await upload.read(1024 * 1024)
                    if not chunk:
                        break
                    written += len(chunk)
                    if written > MAX_UPLOAD_BYTES:
                        f.close()
                        dest.unlink(missing_ok=True)
                        raise HTTPException(
                            status_code=413,
                            detail=(
                                f"File too large: {name}. Max allowed size is "
                                f"{UPLOAD_MAX_MB}MB. Configure UPLOAD_MAX_MB to increase it."
                            ),
                        )
                    f.write(chunk)
            await upload.close()
            saved.append(str(dest))

        total = ingest_files(saved)
        return {"ingested_files": len(saved), "chunks_added": total, "paths": saved}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
