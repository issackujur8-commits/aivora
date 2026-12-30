
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google import genai

APP_NAME = "AIVORA"
BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
UPLOAD_DIR = BASE_DIR / "uploads"

PUBLIC_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="AIVORA AI Creator Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

class ScriptRequest(BaseModel):
    topic: str
    language: str = "English"
    duration: str = "1 minute"

class SettingsRequest(BaseModel):
    gemini_api_key: str = ""

@app.get("/health")
async def health():
    return {"app": APP_NAME, "status": "online"}

@app.get("/api/settings/status")
async def settings_status():
    return {
        "app": APP_NAME,
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY"))
    }

@app.post("/api/settings")
async def save_settings(data: SettingsRequest):
    if data.gemini_api_key:
        os.environ["GEMINI_API_KEY"] = data.gemini_api_key
    return {"success": True, "message": "API settings received"}

@app.post("/api/generate-script")
async def generate_script(data: ScriptRequest):
    if not data.topic.strip():
        raise HTTPException(400, "Topic is required")

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503, "Gemini API key is missing")

    try:
        client = genai.Client(api_key=key)

        prompt = f"""
        Write a professional video script.

        Topic: {data.topic}
        Language: {data.language}
        Duration: {data.duration}

        Make the script engaging and suitable for video narration.
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return {
            "success": True,
            "script": response.text
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Gemini API error: {str(error)}"
        )

@app.post("/api/upload/{kind}")
async def upload_file(kind: str, file: UploadFile = File(...)):
    allowed = {
        "photo": [".jpg", ".jpeg", ".png", ".webp"],
        "video": [".mp4", ".mov", ".webm"],
        "voice": [".mp3", ".wav", ".m4a"]
    }

    if kind not in allowed:
        raise HTTPException(400, "Invalid upload type")

    extension = Path(file.filename or "").suffix.lower()
    if extension not in allowed[kind]:
        raise HTTPException(400, "Unsupported file format")

    filename = f"{uuid.uuid4().hex}{extension}"
    destination = UPLOAD_DIR / filename
    size = 0

    try:
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > 100 * 1024 * 1024:
                    raise HTTPException(413, "File too large")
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
