# Personalized Networking Assistant

AI-assisted networking support system built with FastAPI and Streamlit. It analyzes event context, generates conversation starters, checks facts through Wikipedia, stores history and feedback, and exposes API documentation through Swagger UI.

## Features

- Event theme extraction from event descriptions
- Personalized conversation starter generation
- Wikipedia exact-title lookup plus search fallback for quick fact checking, with offline fallback for common topics
- Conversation history and feedback tracking
- FastAPI backend with typed Pydantic contracts
- Streamlit frontend for local and Render deployment
- SQLite persistence aligned with the ER model
- Pytest test suite
- Render free-tier deployment files

## Tech Stack

- Python 3.11+
- FastAPI
- Streamlit
- SQLAlchemy + SQLite
- Requests
- Pytest + httpx TestClient

The app uses lightweight local NLP logic by default so it can run on Render free tier. Optional Hugging Face model integration can be added later with hosted inference or a larger paid instance.

No API key is required for the current version. The app uses public Wikipedia endpoints and local rule-based generation. Wikipedia requests include a project `User-Agent` header because Wikimedia may reject generic script requests with `403 Forbidden`. For combined queries such as `blockchain in healthcare`, the app builds a scoped answer from relevant Wikipedia concepts instead of returning an unrelated closest search hit. If needed, it rejects unrelated matches and uses offline fallback text.

## Project Structure

```text
app/
  database.py
  main.py
  models/
    database.py
    schemas.py
  routers/
    conversation.py
  services/
    event_analyzer.py
    fact_checker.py
    feedback_logger.py
    history_logger.py
    topic_generator.py
frontend/
  streamlit_app.py
tests/
  test_event_analyzer.py
  test_fact_checker.py
  test_routes.py
  test_topic_generator.py
tools/
  generate_document.py
```

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the FastAPI backend:

```powershell
uvicorn app.main:app --reload
```

Run the Streamlit frontend in a second terminal:

```powershell
streamlit run frontend/streamlit_app.py
```

Or start both local services with:

```powershell
.\scripts\start_local.ps1
```

Open:

- Streamlit UI: http://localhost:8501
- FastAPI Swagger UI: http://127.0.0.1:8000/docs

## Tests

```powershell
pytest
```

## Render Free Deployment

This repository includes `render.yaml` and `start_render.sh`.

The dependency set intentionally avoids `torch`, `transformers`, DistilBERT, and GPT-2 model downloads so the service is suitable for Render's 500 MB free-tier memory limit.

1. Push the project to GitHub.
2. In Render, create a new Blueprint or Web Service from the GitHub repository.
3. Use Python 3.11+.
4. Build command: `pip install -r requirements.txt`
5. Start command: `bash start_render.sh`

Render exposes one public port. The start script launches FastAPI on an internal port and Streamlit on Render's public `$PORT`.

## GitHub Push

```powershell
git init
git add .
git commit -m "Build personalized networking assistant"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

## API Endpoints

- `GET /` health check
- `POST /analyze-event`
- `POST /generate-conversation`
- `POST /fact-check`
- `POST /feedback`
- `GET /history`
- `GET /feedback`
- `GET /logs`

## Documentation

The full project report is generated as `document.docx`.
