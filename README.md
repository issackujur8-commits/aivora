
# AIVORA – AI Creator Studio

**Create Beyond Imagination.**

AIVORA is an AI-powered creative platform designed to bring photo, video, avatar, voice and script creation workflows into one unified workspace.

## Features

- AI Photo Studio
- AI Video Studio
- Photo Avatar Upload
- Video Avatar Upload
- Voice Upload Studio
- AI Script Studio
- English, Hindi and Hinglish language options
- Multiple video duration options
- Gemini API configuration
- Custom server configuration
- Backend health monitoring
- Responsive web dashboard

## Technology Stack

- Python
- FastAPI
- Uvicorn
- HTML5
- CSS3
- JavaScript
- Google Gemini API
- Pillow

## Project Structure

```text
aivora/
├── app.py
├── requirements.txt
├── render.yaml
├── .gitignore
├── .env.example
├── README.md
└── public/
    └── index.html
```

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables.

Start the backend:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

Open:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

## API Endpoints

| Endpoint | Method |
|---|---|
| / | GET |
| /health | GET |
| /api/settings/status | GET |
| /api/settings | POST |
| /api/generate-script | POST |
| /api/upload/{kind} | POST |

## Environment Variables

Configure API keys privately through environment variables.

- GEMINI_API_KEY
- HEYGEN_API_KEY
- ELEVENLABS_API_KEY

Never publish real API keys in GitHub.

## Deployment

The project includes a Render deployment configuration in `render.yaml`.

The frontend can also be hosted separately using a static hosting provider.

## Development Status

This is an initial AIVORA project foundation. Actual AI photo generation, video generation, avatar animation, lip-sync and voice cloning require additional provider integrations.

## License

Copyright 2026 AIVORA. All rights reserved.
