import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


def load_environment() -> None:
    root = Path(__file__).resolve().parent.parent
    dotenv_path = root / ".env"
    dotenv_example_path = root / ".env.example"

    if dotenv_path.exists():
        load_dotenv(dotenv_path=dotenv_path, override=False)
    elif dotenv_example_path.exists():
        load_dotenv(dotenv_path=dotenv_example_path, override=False)


load_environment()


def get_llm() -> ChatOpenAI:
    base_url = os.getenv("LM_STUDIO_BASE_URL", "http://127.0.0.1:1234/v1")
    api_key = os.getenv("LM_STUDIO_API_KEY", "lm-studio")
    model = os.getenv("LM_STUDIO_MODEL")

    if not model:
        raise ValueError("LM_STUDIO_MODEL is not set. Copy .env.example to .env and configure the model name.")

    return ChatOpenAI(
        base_url=base_url,
        api_key=api_key,
        model=model,
        temperature=0.2,
    )