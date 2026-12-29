# NOTICE2ACTION

**Turn complicated documents into clear actions.**

NOTICE2ACTION is an AI-powered document intelligence platform. It helps people understand university announcements, scholarships, internships, government notices, and other complicated documents by extracting the information they actually need and turning it into checklists, deadlines, and grounded answers.

## Problem statement

People regularly receive long notices and struggle to identify requirements, eligibility, fees, and deadlines. Summaries alone are not enough. Users need structured facts, source references, and a clear next step.

## Solution overview

Upload a PDF, DOCX, PNG, or JPG. NOTICE2ACTION extracts text, classifies the document, summarizes it, extracts structured fields with evidence, generates an action checklist, tracks deadlines, and answers questions with page citations. If information is missing, the system says so instead of inventing facts.

## Key features

- Document upload with drag-and-drop, validation, and real processing states
- PDF and DOCX text extraction, with optional OCR for images and scanned PDFs
- Document classification, summaries, and structured extraction
- Action checklist with priorities, completion, editing, and filters
- Deadline list, timeline, and calendar views
- RAG document chat with citations
- Eligibility analysis against a user profile
- English and Burmese output
- PDF and JSON export
- JWT authentication and per-user data isolation
- Clearly labeled demo mode when no AI API key is configured

## Screenshots

Place screenshots here after running the app:

- `docs/screenshots/overview.png`
- `docs/screenshots/upload.png`
- `docs/screenshots/analysis.png`
- `docs/screenshots/assistant.png`

## Architecture

The frontend is a Next.js App Router application. The backend is FastAPI with SQLAlchemy models, Alembic migrations, document extraction services, a RAG pipeline, and export services. See `docs/architecture.md`.

## Technology stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS, Lucide React
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic
- AI: OpenAI-compatible API, local demo analysis, sentence-transformer or hash embeddings
- Documents: PyMuPDF, python-docx, optional Tesseract OCR
- Database: PostgreSQL, with SQLite supported for local development and tests
- Infrastructure: Docker Compose

## Project structure

```
NOTICE2ACTION/
  frontend/
  backend/
  sample_documents/
  docs/
  scripts/
  docker-compose.yml
  .env.example
  README.md
```

## Quick start

1. Copy `.env.example` to `.env`.
2. Start the backend.
3. Start the frontend.
4. Register an account and upload a document or import a sample.

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API docs are available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | JWT signing secret |
| `DATABASE_URL` | SQLAlchemy database URL |
| `UPLOAD_DIR` | Uploaded file storage directory |
| `OPENAI_API_KEY` | Optional live AI key |
| `OPENAI_BASE_URL` | OpenAI-compatible API base URL |
| `OPENAI_MODEL` | Chat model name |
| `DEMO_MODE` | Force labeled demo/local analysis |
| `EMBEDDING_PROVIDER` | `auto` or `local-hash` |
| `OCR_ENABLED` | Enable OCR when Tesseract is available |
| `TESSERACT_CMD` | Optional Tesseract executable path |
| `CORS_ORIGINS` | Allowed frontend origins |
| `NEXT_PUBLIC_API_URL` | Frontend API base URL |

Never commit a real `.env` file.

## Database setup

For local development without PostgreSQL, keep:

```
DATABASE_URL=sqlite:///./notice2action.db
```

For PostgreSQL:

```
DATABASE_URL=postgresql+psycopg://notice2action:notice2action@localhost:5432/notice2action
```

Apply migrations:

```bash
cd backend
alembic upgrade head
```

The API also creates tables on startup for local convenience.

## Docker

Docker is not required for local development. If Docker is installed:

```bash
copy .env.example .env
docker compose up --build
```

## Demo mode

If `OPENAI_API_KEY` is empty or `DEMO_MODE=true`, NOTICE2ACTION runs in demo mode.

Demo mode:

- Accepts uploads
- Extracts text locally
- Produces structured analysis from the document text
- Supports grounded chat with citations
- Labels results as demo mode in the UI and API

Sample documents are in `sample_documents/`:

1. `scholarship_announcement.pdf`
2. `internship_announcement.pdf`
3. `university_examination_notice.pdf`

Import them from the upload page.

## AI provider configuration

Set:

```
OPENAI_API_KEY=your-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
DEMO_MODE=false
```

Any OpenAI-compatible provider can be used by changing the base URL and model.

## API documentation

Main routes:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/documents/upload`
- `GET /api/documents`
- `GET /api/documents/{document_id}`
- `DELETE /api/documents/{document_id}`
- `GET /api/documents/{document_id}/download`
- `POST /api/documents/{document_id}/analyze`
- `GET /api/documents/{document_id}/analysis`
- `GET /api/actions`
- `POST /api/actions`
- `PATCH /api/actions/{action_id}`
- `GET /api/deadlines`
- `POST /api/documents/{document_id}/chat`
- `POST /api/documents/{document_id}/eligibility`
- `GET /api/documents/{document_id}/export/pdf`
- `GET /api/documents/{document_id}/export/json`
- `GET /api/dashboard`

Interactive docs: `http://localhost:8000/docs`

## Testing

Backend:

```bash
cd backend
pytest
```

Frontend production build:

```bash
cd frontend
npm run build
```

## Known limitations

- Live AI requires a configured OpenAI-compatible API key.
- OCR requires Tesseract to be installed on the host.
- Ambiguous numeric dates such as `03/04/2027` are left unconfirmed.
- SQLite is supported for local development; PostgreSQL is recommended for deployment.
- Sentence Transformers are optional. If the model cannot be loaded, a local hash embedding fallback is used.
- PDF export currently uses Latin-capable fonts, so Burmese glyphs may not render in exported PDFs.

## Future improvements

- pgvector-native similarity search
- Calendar integrations
- Richer Burmese OCR
- Shared team workspaces
- Email deadline reminders

## GitHub Pages demo

The docs/ folder is a static export of the NOTICE2ACTION frontend for GitHub Pages. It runs in the browser without a separate FastAPI server: the unchanged FastAPI backend runs inside the browser through Pyodide (Python compiled to WebAssembly), in demo mode. Create an account, then import a sample document or upload a PDF, DOCX, PNG, or JPG. Analysis, the action checklist, deadlines, document chat with citations, eligibility analysis, and PDF export work in the browser. Data is stored in this browser (IndexedDB), and Reset demo in the bottom banner clears it.

Known limits of the static demo: the first load downloads about 45 MB of runtime files; Export JSON does not download because the frontend treats JSON responses as data (same as the source app); OCR for images and scanned PDFs is not available because Tesseract is not included.

The export uses the base path /notice2action, which matches https://mondaylin999-oss.github.io/notice2action/. Set Pages to deploy from the main branch and the /docs folder. The original docs/architecture.md and docs/screenshots/ are kept.

Rebuild the static demo after frontend UI changes:

```bash
cd frontend
npm install
npm run build:pages
```

The Next.js and FastAPI source at the repository root is unchanged and still runs locally as described above.
