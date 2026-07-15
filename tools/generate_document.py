from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH


def add_heading(document, text, level=1):
    heading = document.add_heading(text, level=level)
    if level == 0:
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER


def build_document():
    document = Document()
    add_heading(document, "Personalized Networking Assistant", 0)
    document.add_paragraph("Project Documentation and Deployment Guide")

    add_heading(document, "1. Project Overview", 1)
    document.add_paragraph(
        "The Personalized Networking Assistant is a full-stack AI-oriented application "
        "that helps users generate professional conversation starters for networking events. "
        "It combines event theme extraction, conversation prompt generation, Wikipedia-based "
        "fact checking with exact-title lookup, Wikipedia search fallback, offline fallback behavior, "
        "interaction history, feedback tracking, and API documentation."
    )

    add_heading(document, "2. ER Model", 1)
    document.add_paragraph(
        "The data model contains User Profile, Event Context, Networking Session, "
        "Generated Starter, Wikipedia Fact Check, Log Entry, and Feedback Entry tables. "
        "A user and an event can each have many networking sessions. Each session can have "
        "many generated starters, fact checks, and log entries."
    )

    table = document.add_table(rows=1, cols=3)
    hdr = table.rows[0].cells
    hdr[0].text = "Entity"
    hdr[1].text = "Primary Key"
    hdr[2].text = "Main Attributes"
    rows = [
        ("User Profile", "user_id", "bio_text, current_event_cache"),
        ("Event Context", "event_id", "event_description, analyzed_themes"),
        ("Networking Session", "session_id", "user_id, event_id, session_timestamp"),
        ("Generated Starter", "starter_id", "session_id, starter_text, context_prompt_used"),
        ("Wikipedia Fact Check", "fact_check_id", "session_id, verified_query_text, verification_status, wikipedia_source_url"),
        ("Log Entry", "log_id", "session_id, action_type, payload_json, timestamp"),
        ("Feedback Entry", "feedback_id", "suggestion, action, timestamp"),
    ]
    for entity, key, attrs in rows:
        cells = table.add_row().cells
        cells[0].text = entity
        cells[1].text = key
        cells[2].text = attrs

    add_heading(document, "3. Architecture", 1)
    document.add_paragraph(
        "The system follows a modular architecture. Streamlit provides the browser UI, "
        "FastAPI exposes typed REST endpoints, service modules hold application logic, "
        "and SQLite stores normalized project data. This separation makes the project easy "
        "to test, deploy, and extend."
    )

    add_heading(document, "4. Main Features", 1)
    for feature in [
        "Event theme extraction from natural language event descriptions.",
        "Personalized professional conversation starter generation.",
        "Wikipedia exact-title lookup plus search fallback for quick fact verification.",
        "Offline reference fallback for common fact-checking topics when Wikipedia is unreachable.",
        "Conversation history tracking.",
        "Like/dislike feedback logging.",
        "Swagger UI for API testing.",
    ]:
        document.add_paragraph(feature, style="List Bullet")

    add_heading(document, "5. Technology Stack", 1)
    for item in [
        "Python 3.11+ for backend and application logic.",
        "FastAPI for REST APIs and OpenAPI documentation.",
        "Streamlit for the frontend user interface.",
        "SQLAlchemy and SQLite for persistence.",
        "Requests for external Wikipedia API calls.",
        "Pytest and httpx TestClient for testing.",
        "Render free tier for deployment.",
        "Git and GitHub for version control.",
    ]:
        document.add_paragraph(item, style="List Bullet")

    document.add_paragraph(
        "No API key is required for the current version. The application uses local "
        "rule-based generation and public Wikipedia endpoints. Wikipedia requests include "
        "a project User-Agent header because Wikimedia may reject generic script requests "
        "with HTTP 403 Forbidden. For combined queries such as blockchain in healthcare, "
        "the app builds a scoped answer from relevant Wikipedia concepts instead of returning "
        "an unrelated closest search hit. If needed, it rejects unrelated matches and falls "
        "back to local reference text. Paid AI providers such as "
        "OpenAI, Gemini, Anthropic, Groq, or Hugging Face Inference would require API keys "
        "only if added later."
    )

    add_heading(document, "6. API Endpoints", 1)
    for endpoint in [
        "GET / - health check.",
        "POST /analyze-event - extracts event topics.",
        "POST /generate-conversation - generates starters and stores a session.",
        "POST /fact-check - verifies a topic with Wikipedia.",
        "POST /feedback - saves like/dislike feedback.",
        "GET /history - returns previous conversation sessions.",
        "GET /feedback - returns feedback history.",
        "GET /logs - returns system audit logs.",
    ]:
        document.add_paragraph(endpoint, style="List Bullet")

    add_heading(document, "7. Local Setup", 1)
    document.add_paragraph("Create and activate a virtual environment, then install dependencies:")
    document.add_paragraph("python -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1\npip install -r requirements.txt")
    document.add_paragraph("Run FastAPI: uvicorn app.main:app --reload")
    document.add_paragraph("Run Streamlit: streamlit run frontend/streamlit_app.py")

    add_heading(document, "8. Testing", 1)
    document.add_paragraph(
        "The project uses pytest. Tests cover event analysis, topic generation, "
        "fact-checking behavior with mocks, API route validation, and feedback submission."
    )
    document.add_paragraph("Run tests with: pytest")

    add_heading(document, "9. Render Deployment", 1)
    document.add_paragraph(
        "The project includes render.yaml and start_render.sh for Render deployment. "
        "The Render web service installs requirements, starts FastAPI internally, and exposes "
        "the Streamlit UI on Render's public PORT."
    )
    document.add_paragraph(
        "The current dependency set is designed for Render free tier. It avoids torch, "
        "transformers, DistilBERT, GPT-2 model downloads, and other large runtime assets, "
        "making it suitable for a 500 MB memory-constrained deployment."
    )

    add_heading(document, "10. GitHub Push Commands", 1)
    document.add_paragraph(
        "git init\ngit add .\ngit commit -m \"Build personalized networking assistant\"\n"
        "git branch -M main\ngit remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git\n"
        "git push -u origin main"
    )

    add_heading(document, "11. Future Enhancements", 1)
    for item in [
        "Authentication and persistent user accounts.",
        "Hosted Hugging Face or OpenAI model integration.",
        "Cloud database such as PostgreSQL.",
        "Multilingual conversation starters.",
        "Speech input and voice-based interaction.",
    ]:
        document.add_paragraph(item, style="List Bullet")

    document.save("document.docx")


if __name__ == "__main__":
    build_document()
