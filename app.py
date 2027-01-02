
import os
import uuid
import time
import json
import hmac
import base64
import hashlib
import secrets
import sqlite3
from pathlib import Path
from contextlib import contextmanager

from fastapi import (
    FastAPI, UploadFile, File, HTTPException,
    Request, Response, Depends
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from google import genai

APP_NAME = "AIVORA"
BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
UPLOAD_DIR = BASE_DIR / "uploads"
DB_PATH = BASE_DIR / "aivora_admins.db"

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


# ---------------- DATABASE ----------------

@contextmanager
def database():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_admin_database():
    with database() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'admin',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        owner_email = os.getenv("ADMIN_EMAIL", "").strip().lower()
        owner_password = os.getenv("ADMIN_PASSWORD", "")

        if owner_email and owner_password:
            existing = db.execute(
                "SELECT id FROM admins WHERE email = ?",
                (owner_email,)
            ).fetchone()

            if not existing:
                salt = secrets.token_hex(16)
                password_hash = hash_password(owner_password, salt)

                db.execute(
                    """INSERT INTO admins
                    (email, password_hash, salt, role)
                    VALUES (?, ?, ?, 'owner')""",
                    (owner_email, password_hash, salt)
                )


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        310000
    ).hex()


def verify_password(password, salt, saved_hash):
    calculated = hash_password(password, salt)
    return hmac.compare_digest(calculated, saved_hash)


@app.on_event("startup")
async def startup():
    init_admin_database()


# ---------------- ADMIN SESSION ----------------

SESSION_COOKIE = "aivora_admin_session"
SESSION_DURATION = 8 * 60 * 60


def session_secret():
    secret = os.getenv("ADMIN_SESSION_SECRET", "")
    if len(secret) < 32:
        raise HTTPException(
            503,
            "ADMIN_SESSION_SECRET must be configured with at least 32 characters"
        )
    return secret.encode("utf-8")


def create_session(email):
    payload = {
        "email": email,
        "expires": int(time.time()) + SESSION_DURATION
    }

    raw = json.dumps(payload, separators=(",", ":")).encode()
    encoded = base64.urlsafe_b64encode(raw).decode().rstrip("=")

    signature = hmac.new(
        session_secret(),
        encoded.encode(),
        hashlib.sha256
    ).hexdigest()

    return encoded + "." + signature


def read_session(token):
    try:
        encoded, signature = token.split(".", 1)

        expected = hmac.new(
            session_secret(),
            encoded.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(signature, expected):
            return None

        padded = encoded + "=" * (-len(encoded) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded))

        if payload["expires"] < int(time.time()):
            return None

        return payload["email"]

    except Exception:
        return None


def require_admin(request: Request):
    token = request.cookies.get(SESSION_COOKIE)

    if not token:
        raise HTTPException(401, "Admin login required")

    email = read_session(token)

    if not email:
        raise HTTPException(401, "Session expired. Please log in again.")

    with database() as db:
        admin = db.execute(
            "SELECT id, email, role FROM admins WHERE email = ?",
            (email,)
        ).fetchone()

    if not admin:
        raise HTTPException(401, "Admin account not found")

    return dict(admin)


def require_owner(admin=Depends(require_admin)):
    if admin["role"] != "owner":
        raise HTTPException(403, "Owner Admin permission required")
    return admin


# ---------------- REQUEST MODELS ----------------

class ScriptRequest(BaseModel):
    topic: str
    language: str = "English"
    duration: str = "1 minute"


class SettingsRequest(BaseModel):
    gemini_api_key: str = ""


class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str


class AdminRegisterRequest(BaseModel):
    email: EmailStr
    password: str


# ---------------- GENERAL API ----------------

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

    return {
        "success": True,
        "message": "API settings received"
    }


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
            502,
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


# ---------------- ADMIN API ----------------

@app.post("/api/admin/login")
async def admin_login(data: AdminLoginRequest, response: Response):
    email = str(data.email).strip().lower()

    with database() as db:
        admin = db.execute(
            "SELECT * FROM admins WHERE email = ?",
            (email,)
        ).fetchone()

    if (
        not admin or
        not verify_password(
            data.password,
            admin["salt"],
            admin["password_hash"]
        )
    ):
        raise HTTPException(401, "Invalid email or password")

    token = create_session(email)

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=True,
        samesite="strict",
        max_age=SESSION_DURATION,
        path="/"
    )

    return {
        "success": True,
        "message": "Admin login successful",
        "email": email,
        "role": admin["role"]
    }


@app.get("/api/admin/me")
async def admin_me(admin=Depends(require_admin)):
    return {
        "success": True,
        "admin": admin
    }


@app.post("/api/admin/register")
async def register_admin(
    data: AdminRegisterRequest,
    owner=Depends(require_owner)
):
    email = str(data.email).strip().lower()

    if len(data.password) < 12:
        raise HTTPException(
            400,
            "Admin password must contain at least 12 characters"
        )

    salt = secrets.token_hex(16)
    password_hash = hash_password(data.password, salt)

    try:
        with database() as db:
            db.execute(
                """INSERT INTO admins
                (email, password_hash, salt, role)
                VALUES (?, ?, ?, 'admin')""",
                (email, password_hash, salt)
            )

    except sqlite3.IntegrityError:
        raise HTTPException(409, "Admin email already exists")

    return {
        "success": True,
        "message": "New admin registered successfully"
    }


@app.post("/api/admin/logout")
async def admin_logout(response: Response):
    response.delete_cookie(
        key=SESSION_COOKIE,
        path="/",
        secure=True,
        httponly=True,
        samesite="strict"
    )

    return {
        "success": True,
        "message": "Logged out successfully"
    }


# ---------------- WEBSITE ----------------

app.mount(
    "/",
    StaticFiles(directory=str(PUBLIC_DIR), html=True),
    name="public"
)
