import streamlit as st

from chatbot import FAQChatbot

st.set_page_config(page_title="Customer Support Assistant", layout="centered")

POPULAR_INDICES = [0, 1, 4, 5, 8, 13]
GREETING = {
    "role": "assistant",
    "content": "Hello! I am the support assistant. Ask me about orders, shipping, returns, or payments.",
    "meta": None,
}

CSS = """
<style>
.hero {
    background: linear-gradient(120deg, #4f46e5 0%, #7c3aed 50%, #ec4899 100%);
    padding: 1.6rem 1.8rem;
    border-radius: 16px;
    margin-bottom: 1.2rem;
    box-shadow: 0 8px 24px rgba(79, 70, 229, 0.35);
}
.hero h1 { color: #ffffff; margin: 0; font-size: 1.9rem; }
.hero p { color: rgba(255, 255, 255, 0.92); margin: 0.3rem 0 0 0; }

[data-testid="stChatMessage"] {
    border-radius: 14px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(120deg, #6366f1, #8b5cf6);
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] * {
    color: #ffffff !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    background: #eef2ff;
    border-left: 5px solid #ec4899;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] * {
    color: #1e1b4b !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stCaptionContainer"] * {
    color: #6d28d9 !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #312e81 0%, #6d28d9 60%, #be185d 100%);
}
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p {
    color: #ffffff !important;
}
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left;
    background: rgba(255, 255, 255, 0.14);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.35);
    border-radius: 10px;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255, 255, 255, 0.28);
    border-color: #ffffff;
    color: #ffffff;
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource
def load_bot() -> FAQChatbot:
    return FAQChatbot()


def set_pending(question: str) -> None:
    st.session_state["pending"] = question


def reset_chat() -> None:
    st.session_state.messages = [GREETING.copy()]


def answer(question: str) -> None:
    result = load_bot().get_answer(question)
    meta = None
    if result["matched_question"]:
        meta = f"Matched FAQ: {result['matched_question']}  |  Confidence: {result['score']:.0%}"
    st.session_state.messages.append({"role": "user", "content": question, "meta": None})
    st.session_state.messages.append(
        {"role": "assistant", "content": result["answer"], "meta": meta}
    )


bot = load_bot()

if "messages" not in st.session_state:
    st.session_state.messages = [GREETING.copy()]

with st.sidebar:
    st.markdown("## Popular questions")
    for i in POPULAR_INDICES:
        if i < len(bot.faqs):
            question_text = bot.faqs[i]["question"]
            st.button(question_text, key=f"faq_{i}", on_click=set_pending, args=(question_text,))
    st.markdown("---")
    st.button("Clear chat", key="clear", on_click=reset_chat)

st.markdown(
    """
    <div class="hero">
        <h1>Customer Support Assistant</h1>
        <p>Ask about orders, shipping, returns, and payments.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

pending = st.session_state.pop("pending", None)
user_input = st.chat_input("Type your question here")
question = pending or user_input
if question and question.strip():
    answer(question.strip())

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("meta"):
            st.caption(message["meta"])