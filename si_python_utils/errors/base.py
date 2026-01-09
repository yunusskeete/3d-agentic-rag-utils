from typing import Protocol


class HasStatusCode(Protocol):
    status_code: int


class AppError(Exception, HasStatusCode):
    """Base class for all application-specific errors."""

    def __init__(self, message: str, status_code: int = 500, *, loggable: bool = True):
        self.message = message
        self.status_code = status_code
        self.loggable = loggable
        super().__init__(message)

    def __str__(self) -> str:
        return f"{self.__class__.__name__}: {self.message}"
