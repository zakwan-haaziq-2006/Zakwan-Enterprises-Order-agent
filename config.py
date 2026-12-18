from pydantic import BaseModel, Field
from typing import Literal
from pathlib import Path
from functools import lru_cache


BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseModel):

    DB_PATH: Path = (
        BASE_DIR / "zakwan_agent" / "storage" / "sessions.db"
    )

    app_name: str = "Zakwan Enterprise Chatbot"

    user_id: str = "zakwan"

    model_name: Literal[
        "gemini-3.5-flash",
        "gemini-3.8-flash"
    ] = "gemini-3.5-flash"

    temperature: float = Field(
        default=0.3, ge=0, le=1
    )

    max_output_token: int = Field(
        default=250, gt=10, lt=500
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


def main():
    s = get_settings()
    print(s.DB_PATH)


if __name__ == "__main__":
    main()