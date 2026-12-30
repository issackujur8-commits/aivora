
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

APP_NAME = "AIVORA"
BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
UPLOAD_DIR = BASE_DIR / "uploads"

PUBLIC_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="AIVORA API",
    description="AIVORA AI Creator Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScriptRequest(BaseModel):
    topic: str
    language: str = "English"
    duration: str = "1 minute"

class SettingsRequest(BaseModel):
    gemini_api_key: str = ""

@app.get("/health")
async def health():
    return {
        "app": APP_NAME,
        "status": "online"
    }

@app.get("/api/settings/status")
async def settings_status():
    return {
        "app": APP_NAME,
        "gemini_configured": bool(
            os.getenv("GEMINI_API_KEY")
        ),
        "status": "online"
    }

@app.post("/api/settings")
async def save_settings(data: SettingsRequest):
    if data.gemini_api_key:
        os.environ["GEMINI_API_KEY"] = data.gemini_api_key

    return {
        "success": True,
        "message": "Settings received"
    }

@app.post("/api/generate-script")
async def generate_script(data: ScriptRequest):
    if not data.topic.strip():
        raise HTTPException(
            status_code=400,
            detail="Topic is required"
        )

    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured"
        )

    return {
        "success": False,
        "message": "Gemini generation integration is pending."
    }

@app.post("/api/upload/{kind}")
async def upload_file(
    kind: str,
    file: UploadFile = File(...)
):
    allowed = {
        "photo": [".jpg", ".jpeg", ".png", ".webp"],
        "video": [".mp4", ".mov", ".webm"],
        "voice": [".mp3", ".wav", ".m4a"]
    }

    if kind not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Invalid upload type"
        )

    extension = Path(file.filename or "").suffix.lower()

    if extension not in allowed[kind]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    filename = f"{uuid.uuid4().hex}{extension}"
    destination = UPLOAD_DIR / filename
    size = 0
    max_size = 100 * 1024 * 1024

    try:
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)

                if size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds 100 MB"
                    )

                output.write(chunk)

    except Exception:
        destination.unlink(missing_ok=True)
        raise

    finally:
        await file.close()

    return {
        "success": True,
        "filename": filename,
        "type": kind
    }

app.mount(
    "/",
    StaticFiles(directory=str(PUBLIC_DIR), html=True),
    name="public"
)
