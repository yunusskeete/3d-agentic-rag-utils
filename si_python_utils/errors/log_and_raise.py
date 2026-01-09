from logging import getLogger
from typing import Union

from fastapi import HTTPException

logger = getLogger(__name__)

from typing import NoReturn


def log_and_raise(error: Union[Exception]) -> NoReturn:
    logger.error(str(error))

    status_code: int = getattr(error, "status_code", 500)

    raise HTTPException(status_code=status_code, detail=str(error)) from error
