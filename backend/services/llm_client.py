import os
import logging
from functools import lru_cache
from typing import Optional

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_llm_client() -> Optional[AsyncOpenAI]:
    """Create an asynchronous OpenAI client."""

    api_key = (
        os.getenv("EMERGENT_LLM_KEY")
        or os.getenv("EMERGENT_API_KEY")
        or os.getenv("OPENAI_API_KEY")
    )

    if not api_key:
        logger.warning("No AI API key configured")
        return None

    options = {"api_key": api_key}

    # Route Emergent keys through the Emergent integration proxy.
    if api_key.startswith("sk-emergent-"):
        proxy_url = os.getenv(
            "INTEGRATION_PROXY_URL",
            "https://integrations.emergentagent.com"
        ).rstrip("/")

        options["base_url"] = (
            proxy_url if proxy_url.endswith("/llm")
            else f"{proxy_url}/llm"
        )

        app_id = (
            os.getenv("APP_URL")
            or os.getenv("REACT_APP_BACKEND_URL")
        )

        if app_id:
            options["default_headers"] = {"X-App-ID": app_id}

    return AsyncOpenAI(**options)


async def complete_chat(
    system_message: str,
    user_message: str
) -> Optional[str]:
    """Send a message to the AI model and return its response."""

    client = get_llm_client()

    if client is None:
        return None

    try:
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ]
        )

        return response.choices[0].message.content

    except Exception:
        logger.exception("AI request failed")
        return None