
import sys
import asyncio
from pathlib import Path
from html import escape
import time

import streamlit as st


# ==================================================
# PROJECT SETUP
# ==================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from zakwan_agent.runners.runner import (
    create_session,
    list_session,
    get_message,
    stream_message,
    get_pending_order,
    clear_pending_order,
)
from zakwan_agent.tools.order_tools import place_order

from config import get_settings

s = get_settings()


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Zakwan AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# DESIGN SYSTEM
# ==================================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --background: #FFFFFF;
    --sidebar: #F8F8F8;
    --text: #202020;
    --muted: #858585;
    --border: #E8E8E8;
    --bubble: #F2F2F2;
    --accent: #212121;
}


/* ==================================================
   GLOBAL
   ================================================== */

html, body, .stApp {
    background: var(--background);
    color: var(--text);
    font-family: 'Inter', sans-serif;
}

.stApp p,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp button,
.stApp textarea,
.stApp li {
    font-family: 'Inter', sans-serif !important;
}

[data-testid="stHeader"] {
    background: var(--background);
}

footer {
    display: none;
}


/* ==================================================
   MAIN LAYOUT
   ================================================== */

.block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 880px !important;
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem;
    padding-right: 2rem;
}

[data-testid="stMainBlockContainer"]
[data-testid="stVerticalBlock"] {
    gap: 0.85rem;
}


/* ==================================================
   SIDEBAR
   ================================================== */

[data-testid="stSidebar"] {
    background: var(--sidebar);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebarUserContent"] {
    padding: 0.75rem 1rem !important;
}

[data-testid="stSidebarContent"] {
    padding-top: 0 !important;
}

[data-testid="stSidebar"]
[data-testid="stVerticalBlock"] {
    gap: 0.25rem;
}


/* Brand */

.brand {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 24px;
}

.brand-icon {
    width: 34px;
    height: 34px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #212121;
    color: #FFFFFF;
    border-radius: 10px;
    font-size: 20px;
    flex-shrink: 0;
}

.brand-name {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: -0.7px;
    color: #202020;
}

.sidebar-label {
    color: #858585;
    font-size: 12px;
    font-weight: 500;
    margin-top: 24px;
    margin-bottom: 8px;
}


/* Sidebar buttons */

[data-testid="stSidebar"] .stButton button {
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;

    width: 100%;
    min-height: 37px;

    padding: 8px 12px;
    border: none;
    border-radius: 8px;

    background: transparent;
    color: #303030;
    box-shadow: none;
}

[data-testid="stSidebar"] .stButton button > div {
    width: 100% !important;
    text-align: left !important;
}

[data-testid="stSidebar"] .stButton button p {
    width: 100%;
    text-align: left !important;

    font-size: 13px;
    font-weight: 400;
    line-height: 1.4;

    margin: 0;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #EDEDED;
    color: #202020;
}

[data-testid="stSidebar"] button[kind="primary"] {
    background: #E8E8E8;
    color: #202020;
}


/* New chat */

.st-key-new_chat button {
    min-height: 43px !important;
    background: var(--background) !important;
    border: 1px solid #E0E0E0 !important;
    border-radius: 10px !important;
}

.st-key-new_chat button p {
    font-weight: 500 !important;
}

.st-key-new_chat button:hover {
    background: #F0F0F0 !important;
}


/* ==================================================
   MAIN HEADER
   ================================================== */

.chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    width: 100%;
    padding-bottom: 15px;
    margin-bottom: 10px;

    border-bottom: 1px solid #EEEEEE;
}

.chat-header-title {
    font-size: 17px;
    font-weight: 600;
    letter-spacing: -0.5px;
}

.chat-header-caption {
    font-size: 12px;
    color: #858585;
}


/* ==================================================
   WELCOME SCREEN
   ================================================== */

.welcome {
    min-height: 43vh;

    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;

    text-align: center;
}

.welcome-icon {
    width: 56px;
    height: 56px;

    display: flex;
    align-items: center;
    justify-content: center;

    background: #212121;
    color: #FFFFFF;

    font-size: 32px;
    border-radius: 18px;
    margin-bottom: 26px;
}

.welcome-title {
    font-size: clamp(25px, 3vw, 34px);
    font-weight: 600;
    letter-spacing: -1.4px;
    line-height: 1.3;
    color: #202020;
}

.welcome-subtitle {
    max-width: 440px;
    font-size: 14px;
    line-height: 1.7;
    color: #858585;
    margin-top: 12px;
}


/* ==================================================
   USER MESSAGE
   ================================================== */

.user-row {
    display: flex;
    justify-content: flex-end;
    width: 100%;
    margin: 14px 0 8px;
}

.user-bubble {
    max-width: 78%;

    background: var(--bubble);
    color: var(--text);

    padding: 12px 18px;
    border-radius: 22px;

    font-size: 15px;
    line-height: 1.65;

    white-space: pre-wrap;
    overflow-wrap: anywhere;
    box-sizing: border-box;
}


/* ==================================================
   ASSISTANT MESSAGE
   ================================================== */

.assistant-label {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 10px;
    margin-bottom: 2px;
}

.assistant-icon {
    width: 30px;
    height: 30px;

    display: flex;
    align-items: center;
    justify-content: center;

    background: #212121;
    color: #FFFFFF;

    border-radius: 9px;
    font-size: 18px;
    flex-shrink: 0;
}

.assistant-name {
    font-size: 13px;
    font-weight: 600;
    color: #303030;
}

.status-pulse {
    font-size: 13px;
    color: var(--muted);
    padding: 4px 0;
    animation: statusPulse 1.4s ease-in-out infinite;
}

@keyframes statusPulse {
    0%, 100% { opacity: 0.45; }
    50% { opacity: 1; }
}

[data-testid="stMainBlockContainer"]
[data-testid="stMarkdownContainer"] p {
    font-size: 15px;
    line-height: 1.8;
}


/* ==================================================
   CHAT COMPOSER
   ================================================== */

[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background: var(--background) !important;
}

[data-testid="stBottomBlockContainer"] {
    max-width: 880px !important;
    margin: 0 auto;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    padding-bottom: 24px !important;
}

[data-testid="stChatInput"] {
    background: #FFFFFF !important;

    border: 1px solid #DDDDDD !important;
    border-radius: 26px !important;

    padding: 5px 7px;
    overflow: hidden;

    box-shadow:
        0 3px 12px rgba(0,0,0,0.045);
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #202020 !important;

    font-size: 15px !important;
    font-family: 'Inter', sans-serif !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #999999;
}

[data-testid="stChatInput"] button {
    background: #212121 !important;
    color: #FFFFFF !important;

    border-radius: 50% !important;
    border: none !important;
}

[data-testid="stChatInput"] button:disabled {
    background: #EAEAEA !important;
    color: #AAAAAA !important;
}


/* ==================================================
   MARKDOWN AND CODE
   ================================================== */

[data-testid="stMarkdownContainer"] {
    overflow-wrap: anywhere;
}

[data-testid="stCodeBlock"] {
    border-radius: 12px;
}

[data-testid="stMarkdownContainer"] pre {
    border-radius: 12px;
}


/* ==================================================
   SCROLLBAR
   ================================================== */

::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-thumb {
    background: #D5D5D5;
    border-radius: 10px;
}

::-webkit-scrollbar-track {
    background: transparent;
}


/* ==================================================
   MOBILE
   ================================================== */

@media (max-width: 768px) {

    .block-container,
    [data-testid="stMainBlockContainer"],
    [data-testid="stBottomBlockContainer"] {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .user-bubble {
        max-width: 90%;
    }

    .welcome-title {
        font-size: 26px;
    }

}

</style>
""")


# ==================================================
# SESSION STATE
# ==================================================

if "event_loop" not in st.session_state:
    st.session_state.event_loop = asyncio.new_event_loop()

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "user_id" not in st.session_state:
    st.session_state.user_id = s.user_id

if "pending_order" not in st.session_state:
    st.session_state.pending_order = None


# ==================================================
# ASYNC BRIDGE
# ==================================================

def run_async(coro):
    return st.session_state.event_loop.run_until_complete(
        coro
    )


def run_stream(async_generator):

    try:
        while True:

            try:
                kind, payload = run_async(
                    async_generator.__anext__()
                )

                if not payload:
                    continue

                if kind in ("status", "pending_order"):
                    yield (kind, payload)
                else:
                    # Break large chunks into smaller pieces
                    for i in range(0, len(payload), 4):
                        yield ("text", payload[i:i + 4])
                        time.sleep(0.012)

            except StopAsyncIteration:
                break

    finally:
        run_async(async_generator.aclose())

# ==================================================
# UI COMPONENTS
# ==================================================

def render_user_message(text: str):

    safe_text = escape(text)

    st.html(
        '<div class="user-row">'
        '<div class="user-bubble">'
        f'{safe_text}'
        '</div>'
        '</div>'
    )


def render_assistant_label():

    st.html(
        '<div class="assistant-label">'
        '<div class="assistant-icon">✦</div>'
        '<div class="assistant-name">Zakwan AI</div>'
        '</div>'
    )


def render_assistant_message(text: str):

    with st.container():

        render_assistant_label()

        st.markdown(text)


def render_welcome():

    st.html(
        '<div class="welcome">'
        '<div class="welcome-icon">✦</div>'
        '<div class="welcome-title">'
        'How can I help you today?'
        '</div>'
        '<div class="welcome-subtitle">'
        'Your intelligent enterprise assistant. '
        'Ask questions, explore ideas, and find answers.'
        '</div>'
        '</div>'
    )


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.html(
        '<div class="brand">'
        '<div class="brand-icon">✦</div>'
        '<div class="brand-name">Zakwan AI</div>'
        '</div>'
    )

    new_user_id = st.text_input(
        "User",
        value=st.session_state.user_id,
        key="user_id_input",
        placeholder="Enter username...",
    ).strip()

    if new_user_id and new_user_id != st.session_state.user_id:
        st.session_state.user_id = new_user_id
        st.session_state.session_id = None
        st.rerun()

    if st.button(
        "＋ New chat",
        key="new_chat",
        use_container_width=True
    ):

        st.session_state.session_id = None
        st.rerun()

    st.html(
        '<div class="sidebar-label">'
        'Recent conversations'
        '</div>'
    )

    try:

        sessions = run_async(list_session(user_id=st.session_state.user_id))

        if not sessions:
            st.caption("No conversations yet.")

        for session in sessions:

            active = (
                session["id"] ==
                st.session_state.session_id
            )

            if st.button(
                session["title"],
                key=f'chat_{session["id"]}',
                use_container_width=True,
                type="primary" if active else "secondary"
            ):

                st.session_state.session_id = session["id"]
                st.rerun()

    except Exception as e:

        st.error(f"Unable to load conversations: {e}")


# ==================================================
# MAIN HEADER
# ==================================================

st.html(
    '<div class="chat-header">'
    '<div class="chat-header-title">Zakwan AI</div>'
    '<div class="chat-header-caption">'
    'Enterprise assistant'
    '</div>'
    '</div>'
)


# ==================================================
# LOAD MESSAGES
# ==================================================

messages = []

if st.session_state.session_id is not None:

    try:

        messages = run_async(
            get_message(
                st.session_state.session_id,
                user_id=st.session_state.user_id,
            )
        )

    except Exception as e:

        st.error(f"Unable to load messages: {e}")


# ==================================================
# WELCOME SCREEN
# ==================================================

welcome = st.empty()

GREETING_MESSAGE = (
    "Hi! I'm the **Zakwan Enterprises** order assistant. "
    "I can show you our available products, calculate order totals, "
    "help you place an order, or check an existing order. How can I help you today?"
)

if not messages:

    with welcome.container():

        render_welcome()
        render_assistant_message(GREETING_MESSAGE)


# ==================================================
# CONVERSATION HISTORY
# ==================================================

for message in messages:

    if message["role"] == "user":

        render_user_message(message["text"])

    elif message["role"] == "assistant":

        render_assistant_message(message["text"])


# ==================================================
# ORDER CONFIRMATION CARD
# ==================================================

pending = st.session_state.pending_order
if pending:
    with st.container(border=True):
        st.markdown("**Order Summary — Ready to Confirm**")
        st.markdown(
            f"- **Product:** {pending['product']}\n"
            f"- **Quantity:** {pending['quantity']}\n"
            f"- **Total:** ₹{pending['total']:.2f} {pending['currency']}\n"
            f"- **Name:** {pending['customer_name']}\n"
            f"- **Phone:** {pending['phone_number']}\n"
            f"- **Address:** {pending['delivery_address']}"
        )
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Place Order", key="confirm_place_order", type="primary", use_container_width=True):
                result = place_order(
                    customer_name=pending["customer_name"],
                    product_id=pending["product_id"],
                    quantity=pending["quantity"],
                    delivery_address=pending["delivery_address"],
                    phone_number=pending["phone_number"],
                )
                st.session_state.pending_order = None
                if result.get("status") == "success":
                    st.success(
                        f"Thank you for your order! Order #{result['order_id']} "
                        f"for {result['quantity']}x {result['product']} (₹{result['total']:.2f}) has been placed."
                    )
                else:
                    st.error(result.get("message", "Could not place order."))
        with col2:
            if st.button("Cancel", key="cancel_place_order", use_container_width=True):
                st.session_state.pending_order = None
                st.rerun()


# ==================================================
# CHAT INPUT
# ==================================================

prompt = st.chat_input("Message Zakwan AI...")


# ==================================================
# STREAMING RESPONSE
# ==================================================

if prompt and prompt.strip():

    welcome.empty()

    try:

        if st.session_state.session_id is None:

            session = run_async(create_session(user_id=st.session_state.user_id))
            st.session_state.session_id = session.id

        render_user_message(prompt)

        with st.container(key="assistant_response"):

            render_assistant_label()

            generator = run_stream(
                stream_message(
                    session_id=st.session_state.session_id,
                    user_id=st.session_state.user_id,
                    message=prompt
                )
            )

            try:
                status_box = st.empty()
                status_box.html('<div class="status-pulse">Thinking...</div>')
                first_chunk = None

                for kind, payload in generator:
                    if kind == "status":
                        status_box.html(f'<div class="status-pulse">{escape(payload)}</div>')
                    elif kind == "pending_order":
                        st.session_state.pending_order = payload
                    elif kind == "text":
                        first_chunk = payload
                        break

                status_box.empty()

                def response_stream():

                    if first_chunk is not None:
                        yield first_chunk

                    for kind, payload in generator:
                        if kind == "pending_order":
                            st.session_state.pending_order = payload
                        elif kind == "text":
                            yield payload

                # Begin smooth streaming
                response = st.write_stream(
                    response_stream()
                )

            finally:
                generator.close()

        if response:
            st.rerun()
        else:
            st.warning("No response was generated.")

    except Exception as e:

        st.error(f"Unable to generate response: {e}")