import os
from pathlib import Path


APP_NAME = "Personalized Networking Assistant"
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{(DATA_DIR / 'networking_assistant.sqlite3').as_posix()}",
)

FACT_CHECK_API = "https://en.wikipedia.org/api/rest_v1/page/summary"

DEFAULT_EVENT_LABELS = [
    "AI",
    "healthcare",
    "blockchain",
    "education",
    "sustainability",
    "robotics",
    "finance",
    "cloud computing",
    "cybersecurity",
    "data science",
    "public health",
    "entrepreneurship",
]
