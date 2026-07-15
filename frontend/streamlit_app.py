import os

import requests
import streamlit as st


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Personalized Networking Assistant",
    page_icon="🤝",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        [data-testid="stToolbar"], .stAppDeployButton, #MainMenu, footer,
        .stMarkdown a[href^="#"] { display: none !important; }
        .block-container { max-width: 840px; padding-top: 2.5rem; padding-bottom: 3rem; }
        .hero {
            padding: 2rem; border-radius: 22px; color: #ffffff;
            background: linear-gradient(135deg, #164e63 0%, #0f766e 55%, #14b8a6 100%);
            margin-bottom: 1.5rem; box-shadow: 0 14px 32px rgba(15, 118, 110, .22);
        }
        .hero h1 { margin: 0 0 .45rem; color: #e0f2fe; font-size: 2rem; line-height: 1.15; }
        .hero p { margin: 0; color: #ccfbf1; font-size: 1.05rem; }
        .section-label { color: #0f766e; font-size: .78rem; font-weight: 700;
            letter-spacing: .08em; text-transform: uppercase; margin: 1.6rem 0 .25rem; }
        .section-heading { font-size: 1.45rem; font-weight: 700; margin: 0 0 .8rem; }
        .result-card, .history-card {
            background: #ffffff; border: 1px solid #dbeafe; border-radius: 14px;
            padding: 1rem 1.15rem; margin: .7rem 0; box-shadow: 0 3px 10px rgba(15, 23, 42, .04);
        }
        .result-card p { margin: 0; color: #1e293b; line-height: 1.55; }
        .history-card { border-left: 4px solid #14b8a6; }
        div.stButton > button, div.stLinkButton > a {
            border-radius: 9px; font-weight: 600; min-height: 2.55rem;
        }
        div.stButton > button[kind="primary"] {
            background: #0f766e; border-color: #0f766e;
        }
        div.stButton > button[kind="primary"]:hover { background: #115e59; border-color: #115e59; }
        [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
            border-radius: 9px;
        }
        .muted { color: #64748b; font-size: .93rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="hero">
      <h1>Professional Networking Assistant</h1>
      <p>Prepare thoughtful, relevant conversation starters for every networking event.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">Start a conversation</div>', unsafe_allow_html=True)
st.markdown('<div class="section-heading">Tell us about the event</div>', unsafe_allow_html=True)

with st.form("conversation_form"):
    event_description = st.text_area(
        "Event description",
        value=st.session_state.get("event_description", ""),
        placeholder="Example: A networking event about AI in public health.",
        height=115,
    )
    user_interests = st.text_input(
        "Your interests",
        value=st.session_state.get("user_interests", ""),
        placeholder="Example: data ethics, patient safety, machine learning",
        help="Separate each interest with a comma.",
    )
    submitted = st.form_submit_button("Generate conversation starters", type="primary", use_container_width=True)

if submitted:
    interests = [item.strip() for item in user_interests.split(",") if item.strip()]
    if not event_description.strip() or not interests:
        st.warning("Add an event description and at least one interest to continue.")
    else:
        try:
            with st.spinner("Creating personalized suggestions…"):
                response = requests.post(
                    f"{BASE_URL}/generate-conversation",
                    json={"description": event_description, "interests": interests, "bio_text": ""},
                    timeout=20,
                )
                response.raise_for_status()
            st.session_state["conversation"] = response.json()
            st.session_state["event_description"] = event_description
            st.session_state["user_interests"] = user_interests
        except requests.RequestException as exc:
            st.error(f"Could not generate suggestions: {exc}")

if "conversation" in st.session_state:
    data = st.session_state["conversation"]
    st.markdown('<div class="section-label">Your results</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Conversation starters</div>', unsafe_allow_html=True)
    topics = ", ".join(data["topics"])
    st.markdown(f'<p class="muted"><b>Topics found:</b> {topics}</p>', unsafe_allow_html=True)

    for index, suggestion in enumerate(data["suggestions"]):
        st.markdown(f'<div class="result-card"><p>{suggestion}</p></div>', unsafe_allow_html=True)
        like_col, dislike_col, _ = st.columns([1, 1, 6])
        with like_col:
            if st.button("👍 Helpful", key=f"like_{index}"):
                try:
                    requests.post(f"{BASE_URL}/feedback", json={"suggestion": suggestion, "action": "like"}, timeout=10)
                    st.success("Thanks for the feedback!")
                except requests.RequestException:
                    st.warning("Your feedback could not be saved.")
        with dislike_col:
            if st.button("👎", key=f"dislike_{index}"):
                try:
                    requests.post(f"{BASE_URL}/feedback", json={"suggestion": suggestion, "action": "dislike"}, timeout=10)
                    st.info("Feedback noted.")
                except requests.RequestException:
                    st.warning("Your feedback could not be saved.")

st.markdown('<div class="section-label">Verify a fact</div>', unsafe_allow_html=True)
st.markdown('<div class="section-heading">Quick fact-check</div>', unsafe_allow_html=True)
fact_col, fact_button_col = st.columns([4, 1])
with fact_col:
    query = st.text_input("Topic to fact-check", placeholder="Example: blockchain in healthcare", label_visibility="collapsed")
with fact_button_col:
    check_fact = st.button("Check", type="primary", use_container_width=True)

if check_fact:
    if not query.strip():
        st.warning("Enter a topic to fact-check.")
    else:
        try:
            with st.spinner("Checking available sources…"):
                response = requests.post(f"{BASE_URL}/fact-check", json={"query": query}, timeout=20)
                response.raise_for_status()
                result = response.json()
            if result["status"] == "verified":
                st.success(result["summary"])
            else:
                st.warning(result["summary"])
            if result["source_url"]:
                st.link_button("Open source", result["source_url"])
        except requests.RequestException as exc:
            st.error(f"Could not complete the fact-check: {exc}")

st.markdown('<div class="section-label">Your activity</div>', unsafe_allow_html=True)
history_col, feedback_col = st.columns(2)
with history_col:
    show_history = st.button("View conversations", use_container_width=True)
with feedback_col:
    show_feedback = st.button("View feedback", use_container_width=True)

if show_history:
    try:
        st.session_state["history"] = requests.get(f"{BASE_URL}/history", timeout=10).json()
    except requests.RequestException:
        st.error("Could not load your conversation history.")

if show_feedback:
    try:
        st.session_state["feedback"] = requests.get(f"{BASE_URL}/feedback", timeout=10).json()
    except requests.RequestException:
        st.error("Could not load your feedback history.")

for item in st.session_state.get("history", [])[:5]:
    st.markdown(f'<div class="history-card"><b>{item["timestamp"]}</b><br><b>Event:</b> {item["description"]}<br><b>Interests:</b> {", ".join(item["interests"])}<br><b>Topics:</b> {", ".join(item["topics"])}</div>', unsafe_allow_html=True)

for item in st.session_state.get("feedback", [])[:10]:
    icon = "👍" if item["action"] == "like" else "👎"
    st.markdown(f'<div class="history-card">{icon} <b>{item["suggestion"]}</b><br><span class="muted">{item["timestamp"]}</span></div>', unsafe_allow_html=True)
