from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse

from app.config import APP_NAME
from app.database import init_db
from app.routers import conversation


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=APP_NAME, version="1.0.0", lifespan=lifespan)
app.include_router(conversation.router)


@app.get("/", response_class=HTMLResponse)
def root():
    return """
    <!doctype html>
    <html>
      <head>
        <title>Personalized Networking Assistant</title>
        <style>
          body { font-family: Arial, sans-serif; max-width: 760px; margin: 48px auto; line-height: 1.5; }
          a { color: #155eef; font-weight: 600; }
          code { background: #f3f4f6; padding: 2px 6px; border-radius: 4px; }
        </style>
      </head>
      <body>
        <h1>Personalized Networking Assistant API</h1>
        <p>The FastAPI backend is running correctly.</p>
        <p>Open the Streamlit app at <a href="http://localhost:8501">http://localhost:8501</a>.</p>
        <p>Open Swagger API docs at <a href="/docs">/docs</a>.</p>
        <p>If Streamlit is not running, start it in a second terminal:</p>
        <p><code>streamlit run frontend/streamlit_app.py</code></p>
      </body>
    </html>
    """


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)
