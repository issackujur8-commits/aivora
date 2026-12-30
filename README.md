
# AIVORA — AI Creator Studio

**Create. Imagine. Innovate.**

AIVORA is an AI-powered creative studio designed to bring script creation, avatar workflows, voice tools, and digital content creation together in one platform.

## About AIVORA

AIVORA aims to provide creators with a unified workspace for developing AI-assisted creative content.

## Features

### 1. AI Script Studio
- Generate scripts using Google Gemini.
- Select English, Hindi, or Hinglish.
- Choose your preferred video duration.
- Create scripts from a topic or idea.

### 2. Avatar Studio
- Photo upload.
- Video upload.
- Avatar workflow development.
- Reusable uploaded creative assets.

### 3. Voice Studio
- Upload voice recordings.
- Prepare voice-related workflows.
- Future integration with supported voice AI providers.

### 4. AI Video Studio
- Plan video content.
- Prepare scripts for video production.
- Develop avatar video generation workflows.
- Future integration with video generation providers.

### 5. Server and API Integration
- FastAPI backend.
- Google Gemini API integration.
- Configurable server environment.
- Health and connection testing endpoints.

### 6. Progressive Web App
- Mobile-friendly interface.
- Installable website support.
- Web app manifest.
- Service worker and offline fallback page.

## Technology Stack

- Python
- FastAPI
- HTML5
- CSS3
- JavaScript
- Google Gemini API
- Uvicorn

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
    ├── index.html
    ├── style.css
    ├── script.js
    ├── manifest.json
    ├── sw.js
    ├── icon.svg
    ├── offline.html
    ├── robots.txt
    ├── sitemap.xml
    ├── privacy.html
    ├── terms.html
    ├── contact.html
    ├── about.html
    └── 404.html
```

## Run Locally

### Step 1: Clone the repository

```bash
git clone YOUR-GITHUB-REPOSITORY-URL
cd aivora
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure the Gemini API key

Set your API key as an environment variable.

Linux / Termux:

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Never publish your real API key in GitHub.

### Step 4: Start the server

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

Open:

```text
http://127.0.0.1:8000
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Website homepage |
| GET | `/health` | Server health check |
| GET | `/api/settings/status` | API configuration status |
| POST | `/api/settings` | Configure session API key |
| POST | `/api/generate-script` | Generate AI script |
| POST | `/api/upload/{kind}` | Upload creative assets |

## Environment Variables

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API access |
| `HEYGEN_API_KEY` | Optional video provider integration |
| `ELEVENLABS_API_KEY` | Optional voice provider integration |
| `PORT` | Server port |

Configure private keys in your hosting provider's environment settings.

## Deployment

AIVORA includes a `render.yaml` configuration for deployment on Render.

1. Push the project files to GitHub.
2. Open Render.
3. Create a new Blueprint or web service.
4. Connect the AIVORA GitHub repository.
5. Configure `GEMINI_API_KEY` in the service environment.
6. Deploy the service.
7. Test the `/health` endpoint.
8. Open the deployed website URL.

Hosting providers may apply usage limits, sleeping policies, storage restrictions, and service quotas.

## Current Development Status

The current project includes a basic website interface, FastAPI backend, file upload endpoints, and Gemini-powered script generation when correctly configured.

Photo generation, realistic talking avatars, voice cloning, lip-sync animation, and complete AI video rendering require additional working integrations and compatible processing services. These features are not claimed as operational until implemented and tested.

## Privacy and Security

- Do not commit API keys or passwords.
- Review the Privacy Policy before uploading personal content.
- Obtain appropriate consent before using someone's photo, video, or voice.
- Use secure hosting and environment variables.

## Legal Pages

- Privacy Policy: `/privacy.html`
- Terms and Conditions: `/terms.html`
- Contact: `/contact.html`
- About: `/about.html`

## Project Goal

Build AIVORA into a unified AI creative platform for scripts, photos, avatars, voices, and videos.

## License

This project does not currently specify an open-source license. All rights are reserved by the project owner unless a license is added.

---

**AIVORA — AI Creator Studio**

Create your ideas. Build your imagination.
