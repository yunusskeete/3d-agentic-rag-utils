import os
from enum import Enum
from typing import Optional, Union

from si_python_utils.model_schemas.common import StrictBaseModel


class GPT(Enum):
    GPT_3_5_TURBO = "gpt-3.5-turbo"
    GPT_4_TURBO = "gpt-4-turbo"
    GPT_4 = "gpt-4"
    GPT_4O = "gpt-4o"


class OpenAITimeoutConfig(StrictBaseModel):
    gpt_timeout: Union[int, float]
    read_timeout: Union[int, float]
    write_timeout: Union[int, float]
    connect_timeout: Union[int, float]


def get_openai_timeout_config() -> OpenAITimeoutConfig:
    return OpenAITimeoutConfig(
        gpt_timeout=float(os.environ.get("GPT_TIMEOUT", 180)),
        read_timeout=float(os.environ.get("GPT_READ_TIMEOUT", 60.0)),
        write_timeout=float(os.environ.get("GPT_WRITE_TIMEOUT", 60.0)),
        connect_timeout=float(os.environ.get("GPT_CONNECT_TIMEOUT", 10.0)),
    )


class OpenAIConfig(StrictBaseModel):
    gpt_type: GPT
    top_p: float
    max_retries: int
    timeout_config: OpenAITimeoutConfig
    max_tokens: Optional[int] = (
        None  # precede with caution, it will cut off the response and could invalidate the JSON output
    )


def get_openai_config() -> OpenAIConfig:
    return OpenAIConfig(
        gpt_type=GPT[os.environ.get("GPT_TYPE")],
        top_p=float(os.environ.get("TOP_P", 0.2)),
        max_retries=int(os.environ.get("MAX_RETRIES", 3)),
        timeout_config=get_openai_timeout_config(),
        max_tokens=int(
            os.environ.get("MAX_TOKENS")
        ),  # precede with caution, it will cut off the response and could invalidate the JSON output
    )
