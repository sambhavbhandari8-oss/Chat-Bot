"""sambhav.ai - a Gemini-powered chatbot built with Streamlit."""

import os

import streamlit as st
from google import genai
from google.genai import errors, types

# ---------- Settings you can change ----------
APP_NAME = "sambhav.ai"
TAGLINE = "Ask anything. Learn, write, code and create."
MODELS = {
    "Smart (Gemini 3.8 Flash)": "gemini-3.8-flash",
    "Fast (Gemini 3.5 Flash-Lite)": "gemini-3.5-flash-lite",
}
STYLES = {
    "Balanced": "Give clear, well organised answers.",
    "Short": "Answer briefly, in a few sentences unless more is truly needed.",
    "Detailed": "Explain thoroughly, step by step, with examples.",
}
SUGGESTIONS = [
    ("💡", "Give me 5 project ideas for a student"),
    ("🐍", "Explain Python lists with examples"),
    ("✉️", "Write a polite leave application"),
    ("📚", "Make me a 7-day study plan"),
]
MAX_HISTORY = 20  # number of past messages sent to the model

st.set_page_config(page_title=APP_NAME, page_icon="✨", layout="centered")

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(1200px 600px at 50% -10%, #2a1b5e 0%, #0e1020 60%);
    }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 820px; padding-top: 3.5rem; }
    .hero { text-align: center; padding: 1.5rem 0 1.25rem; }
    .hero h1 {
        font-size: clamp(2.2rem, 8vw, 3.6rem);
        font-weight: 800;
        margin: 0;
        padding: 0;
        background: linear-gradient(90deg, #a78bfa, #22d3ee, #f472b6);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
    }
    .hero [data-testid="stHeaderActionElements"] { display: none; }
    .hero p { color: #b8bcd6; font-size: clamp(0.95rem, 3.5vw, 1.15rem); margin-top: 0.5rem; }
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 16px;
        padding: 0.9rem 1rem;
    }
    .stButton > button, .stDownloadButton > button {
        border-radius: 14px;
        border: 1px solid rgba(167, 139, 250, 0.4);
        transition: transform 0.15s, border-color 0.15s;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        transform: translateY(-2px);
        border-color: #22d3ee;
    }
    @media (max-width: 640px) {
        .block-container { padding-left: 0.8rem; padding-right: 0.8rem; }
        [data-testid="stChatMessage"] { padding: 0.65rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.session_state.setdefault("messages", [])
st.session_state.setdefault("pending", None)


def read_secret_key() -> str:
    """Look for the API key in Streamlit secrets, then in environment variables."""
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:  # there is no secrets file
        key = ""
    return str(key or os.getenv("GEMINI_API_KEY", "")).strip()


def queue_prompt(text: str) -> None:
    st.session_state.pending = text


def clear_chat() -> None:
    st.session_state.messages = []
    st.session_state.pending = None


def friendly_error(error: Exception) -> str:
    code = getattr(error, "code", None)
    text = str(error).lower()
    if "api key" in text or "api_key" in text or code in (401, 403):
        return "Your API key was rejected. Create a new key in Google AI Studio and paste it again."
    if code == 429:
        return "The free usage limit was reached. Wait a minute (or until tomorrow) and try again."
    if code == 404:
        return "This model is not available for your key. Choose the other model in the sidebar."
    if code and code >= 500:
        return "Google's servers are busy right now. Please try again in a moment."
    return f"Something went wrong: {error}"


def stream_reply(api_key: str, model: str, style: str, prompt: str):
    """Yield the answer piece by piece. Uses the backup model if the first one is unavailable."""
    history = st.session_state.messages[-MAX_HISTORY:]
    contents = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["content"])],
        )
        for m in history
    ]
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))

    config = types.GenerateContentConfig(
        system_instruction=(
            f"You are {APP_NAME}, a friendly and helpful AI assistant. "
            f"Reply in the user's language. {STYLES[style]}"
        )
    )

    client = genai.Client(api_key=api_key)
    candidates = [model] + [m for m in MODELS.values() if m != model]

    for index, name in enumerate(candidates):
        started = False
        try:
            for chunk in client.models.generate_content_stream(
                model=name, contents=contents, config=config
            ):
                if chunk.text:
                    started = True
                    yield chunk.text
            return
        except errors.APIError as error:
            can_retry = error.code in (404, 429, 500, 503)
            if started or not can_retry or index == len(candidates) - 1:
                raise


# ---------- Sidebar ----------
with st.sidebar:
    st.title(f"✨ {APP_NAME}")
    api_key = read_secret_key()
    if not api_key:
        api_key = st.text_input(
            "Gemini API key",
            type="password",
            help="Free key: https://aistudio.google.com/apikey",
        ).strip()
    model_label = st.selectbox("Model", list(MODELS))
    style = st.radio("Answer style", list(STYLES), horizontal=True)
    st.button("🗑️ New chat", on_click=clear_chat, width="stretch")
    if st.session_state.messages:
        transcript = "\n\n".join(
            f"{'You' if m['role'] == 'user' else APP_NAME}: {m['content']}"
            for m in st.session_state.messages
        )
        st.download_button(
            "⬇️ Download chat", transcript, file_name="sambhav_chat.txt", width="stretch"
        )
    st.caption("AI can make mistakes. Check important information.")

# ---------- Main page ----------
typed = st.chat_input("Message sambhav.ai...")
prompt = typed or st.session_state.pending
st.session_state.pending = None

welcome = st.empty()
if not st.session_state.messages and not prompt:
    with welcome.container():
        st.markdown(
            f'<div class="hero"><h1>{APP_NAME}</h1><p>{TAGLINE}</p></div>',
            unsafe_allow_html=True,
        )
        if not api_key:
            st.info("Open the sidebar (top-left arrow) and paste your free Gemini API key to start.")
        columns = st.columns(2)
        for i, (icon, text) in enumerate(SUGGESTIONS):
            columns[i % 2].button(
                f"{icon} {text}",
                key=f"suggestion_{i}",
                on_click=queue_prompt,
                args=(text,),
                width="stretch",
            )

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🧑" if message["role"] == "user" else "✨"):
        st.markdown(message["content"])

if prompt:
    with st.chat_message("user", avatar="🧑"):
        st.markdown(prompt)
    with st.chat_message("assistant", avatar="✨"):
        if not api_key:
            st.warning("Please add your Gemini API key in the sidebar, then send your message again.")
        else:
            answer = ""
            try:
                answer = st.write_stream(
                    stream_reply(api_key, MODELS[model_label], style, prompt)
                )
                if not answer:
                    st.warning("No answer came back. Please try asking in a different way.")
            except Exception as error:  # show a readable message instead of a crash
                st.error(friendly_error(error))
                st.button("🔁 Try again", on_click=queue_prompt, args=(prompt,))
            if answer:
                st.session_state.messages += [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": answer},
                ]
                st.rerun()
