
import asyncio
from typing import AsyncIterator

from dotenv import load_dotenv

load_dotenv()

from google.adk.sessions import DatabaseSessionService
from google.adk.runners import Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.genai import types

from zakwan_agent.agent.agent import root_agent, fallback_agent
from config import get_settings



# ==============================
# CONFIGURATION
# ==============================

s = get_settings()

s.DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

db_url = f"sqlite+aiosqlite:///{s.DB_PATH.as_posix()}"


# ==============================
# SESSION SERVICE AND RUNNER
# ==============================

session_service = DatabaseSessionService(
    db_url=db_url
)

runner = Runner(
    session_service=session_service,
    app_name=s.app_name,
    agent=root_agent
)

fallback_runner = Runner(
    session_service=session_service,
    app_name=s.app_name,
    agent=fallback_agent
)


def _is_rate_limit_error(err: Exception) -> bool:
    msg = str(err).lower()
    return any(
        k in msg
        for k in ("429", "resource_exhausted", "resourceexhausted", "quota", "rate limit")
    )


# ==============================
# EVENT TEXT EXTRACTION
# ==============================

def event_text(event) -> str:

    result = ""

    if event.content and event.content.parts:

        for part in event.content.parts:

            if getattr(part, "thought", False):
                continue

            if part.text:
                result += part.text

    return result


# ==============================
# CREATE SESSION
# ==============================

async def create_session(user_id: str, state: dict | None = None):

    return await session_service.create_session(
        app_name=s.app_name,
        user_id = user_id,
        state=state or {}
    )


# ==============================
# GET CONVERSATION HISTORY
# ==============================

async def get_message(
    session_id: str,
    user_id: str = s.user_id,
    app_name: str = s.app_name
):

    session = await session_service.get_session(
        user_id=user_id,
        app_name=app_name,
        session_id=session_id
    )

    if session is None:
        return []

    messages = []

    for event in session.events:

        if getattr(event, "partial", False):
            continue

        if event.author != "user" and not event.is_final_response():
            continue

        text = event_text(event)

        if text:

            role = (
                "user"
                if event.author == "user"
                else "assistant"
            )

            messages.append({
                "role": role,
                "text": text
            })

    return messages


# ==============================
# LIST CONVERSATIONS
# ==============================

async def list_session(
    app_name: str = s.app_name,
    user_id: str = s.user_id,
    limit: int = 20
):

    response = await session_service.list_sessions(
        app_name=app_name,
        user_id=user_id
    )

    sessions = sorted(
        response.sessions,
        key=lambda session: session.last_update_time,
        reverse=True
    )[:limit]

    result = []

    for session in sessions:

        messages = await get_message(
            session_id=session.id,
            user_id=user_id,
            app_name=app_name
        )

        title = next(
            (
                message["text"][:40]
                for message in messages
                if message["role"] == "user"
            ),
            "New Chat"
        )

        result.append({
            "id": session.id,
            "title": title
        })

    return result


# ==============================
# NON-STREAMING RESPONSE
# ==============================

async def send_message(
    session_id: str,
    user_id: str,
    message: str
) -> str:

    formatted_msg = types.Content(
        role="user",
        parts=[
            types.Part.from_text(text=message)
        ]
    )

    result = ""

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=formatted_msg
    ):

        if event.is_final_response():

            result += event_text(event)

    return result


TOOLS_STATUS_MESSAGE = {
    "list_products" : "Retriving Products catalogue...",
    "get_products" : "Looking up product details...",
    "calculate_order_total" : "Calculating your order total...",
    "place_order" : "Registering your order...",
    "prepare_order" : "Preparing your order summary...",
    "get_order" : "Retriving your order details..."
}


# ==============================
# STREAMING RESPONSE
# ==============================

async def stream_message(
    session_id: str,
    user_id: str,
    message: str
) -> AsyncIterator[str]:

    formatted_msg = types.Content(
        role="user",
        parts=[
            types.Part.from_text(text=message)
        ]
    )

    run_config = RunConfig(
        streaming_mode=StreamingMode.SSE
    )

    async def _run_with(active_runner: Runner):
        streamed = False

        async for event in active_runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=formatted_msg,
            run_config=run_config
        ):

            if event.author == "user":
                continue

            for call in event.get_function_calls():
                status_msg = TOOLS_STATUS_MESSAGE.get(call.name,
                f"Running {call.name}...")

                yield ("status", status_msg)

            for resp in event.get_function_responses():
                if (
                    resp.name == "prepare_order"
                    and isinstance(resp.response, dict)
                    and resp.response.get("status") == "pending_confirmation"
                ):
                    yield ("pending_order", resp.response["order"])

            text = event_text(event)

            if getattr(event, "partial", False):

                if text:
                    streamed = True
                    yield ("text", text)

            elif event.is_final_response():

                # Avoid repeating the completed text
                # if partial chunks were already streamed.
                if text and not streamed:
                    yield ("text", text)

                streamed = False

    try:
        async for chunk in _run_with(runner):
            yield chunk
    except Exception as e:
        if _is_rate_limit_error(e):
            async for chunk in _run_with(fallback_runner):
                yield chunk
        else:
            raise


async def get_pending_order(session_id: str, user_id: str = s.user_id) -> dict | None:
    session = await session_service.get_session(
        app_name=s.app_name,
        user_id=user_id,
        session_id=session_id,
    )
    if session is None:
        return None
    return session.state.get("pending_order")


async def clear_pending_order(session_id: str, user_id: str = s.user_id):
    session = await session_service.get_session(
        app_name=s.app_name,
        user_id=user_id,
        session_id=session_id,
    )
    if session is not None and "pending_order" in session.state:
        session.state.pop("pending_order", None)


# ==============================
# DELETE SESSION
# ==============================

async def delete_session(session_id: str):

    await session_service.delete_session(
        app_name=s.app_name,
        user_id=s.user_id,
        session_id=session_id
    )


# ==============================
# INDEPENDENT TEST
# ==============================

async def main():

    sessions = await list_session()

    print("Recent conversations:", sessions)


if __name__ == "__main__":
    asyncio.run(main())
