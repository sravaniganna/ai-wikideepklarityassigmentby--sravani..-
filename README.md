# AI Wiki Quiz Generator

**Contents**
- `backend/` - FastAPI backend (Python)
- `frontend/` - Minimal HTML+JS frontend
- `sample_data/` - Example Wikipedia URLs and corresponding sample JSON outputs
- `prompt_templates/` - LangChain prompt templates used for quiz generation

**Notes**
This repository is a starter implementation for the assignment "AI Wiki Quiz Generator".
It provides working code structure, prompt templates, and sample outputs. You will need to
install dependencies and supply an LLM API key (OpenAI / Google Gemini) to enable quiz generation.

## Backend (FastAPI)
- Run with Python 3.10+
- Install dependencies in `backend/requirements.txt`
- Example:
  ```
  cd backend
  python -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  uvicorn main:app --reload --port 8000
  ```
- Endpoints:
  - `POST /generate` JSON `{ "url": "<wikipedia_url>" }` -> starts scraping & quiz generation (sync prototype)
  - `GET /history` -> list past quizzes (reads local sqlite file)
  - `GET /quiz/{id}` -> fetch stored quiz by id

## Frontend
Open `frontend/index.html` in a browser (it assumes backend at http://localhost:8000).

## Sample data
See `sample_data/alan_turing.json` for an example API output.

## Prompt templates
See `prompt_templates/langchain_quiz_prompt.txt` used to instruct the LLM.

**Important**
- This starter code uses a simple SQLite example and a stub LLM call.
- Replace the `generate_quiz_from_text` implementation in `backend/main.py` with an actual LangChain + LLM call,
  and add your API key securely (environment variable).

## Docker (ready-to-run)

This repository contains Dockerfiles for the backend and frontend plus a `docker-compose.yml`.

To build and run with Docker Compose (requires Docker and Docker Compose installed):

```bash
# from the project root (where docker-compose.yml is located)
docker compose up --build
```

- Backend will be available at: http://localhost:8000
- Frontend will be available at: http://localhost:8080

The backend uses SQLite file stored inside the backend image/container. For production you should mount a volume to persist data or use a managed database.
