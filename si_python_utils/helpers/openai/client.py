import os
from typing import Optional

import httpx
from openai import OpenAI

from si_python_utils.configs.openai_config import OpenAIConfig, get_openai_config


def get_openai_client() -> OpenAI:
    return get_openai_client_from_config()


def get_openai_client_from_config(
    openai_config: Optional[OpenAIConfig] = None,
) -> OpenAI:
    openai_config = openai_config or get_openai_config()

    return OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        max_retries=openai_config.max_retries,
        timeout=httpx.Timeout(
            openai_config.timeout_config.gpt_timeout,
            read=openai_config.timeout_config.read_timeout,
            write=openai_config.timeout_config.write_timeout,
            connect=openai_config.timeout_config.connect_timeout,
        ),
    )
