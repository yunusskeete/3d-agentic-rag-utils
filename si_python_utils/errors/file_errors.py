from pathlib import Path
from typing import Union

from .base import AppError


class FileHandlingError(AppError):
    """Raised for errors relating to the handling of files."""

    def __init__(
        self,
        *,
        file_path: Union[str, Path],
        details: str = "Unknown file handling error.",
        status_code: int = 500,
    ):
        super().__init__(
            message=f"Failed when handling file at '{file_path}'. Details: {details}",
            status_code=status_code,
        )
