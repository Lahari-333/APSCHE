from __future__ import annotations


def build_prompt(event_themes: list[str], user_interests: list[str], bio_text: str = "") -> str:
    themes = ", ".join(event_themes)
    interests = ", ".join(user_interests)
    bio_clause = f" My background: {bio_text.strip()}." if bio_text.strip() else ""
    return (
        f"I am attending a networking event focused on {themes}. "
        f"My interests are {interests}.{bio_clause} "
        "Generate concise, professional conversation starters."
    )


def generate_topics(event_themes: list[str], user_interests: list[str], bio_text: str = "") -> list[str]:
    themes = event_themes or ["professional networking"]
    interests = [interest for interest in user_interests if interest.strip()] or ["learning"]

    starters = [
        (
            f"I noticed this event connects {themes[0]} with {interests[0]}. "
            "What trend in that area are you watching most closely right now?"
        ),
        (
            f"My work interests include {', '.join(interests[:2])}. "
            f"How are you seeing those ideas show up in {themes[min(1, len(themes) - 1)]}?"
        ),
        (
            f"I'm trying to understand where {themes[-1]} is heading next. "
            "What practical challenge do you think people in this field should discuss more openly?"
        ),
    ]

    if bio_text.strip():
        starters[0] = (
            f"Given my background in {bio_text.strip()}, I'm curious how you see "
            f"{themes[0]} changing the way teams collaborate."
        )

    return starters
