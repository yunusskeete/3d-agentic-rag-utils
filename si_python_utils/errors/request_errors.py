from .base import AppError


class BadRequestError(AppError):
    """Exception raised for errors arising from bad client requests (e.g. invalid parameters)."""

    def __init__(self, *, details: str = "Bad request."):
        super().__init__(message=details, status_code=400)


class BadPayloadError(AppError):
    """Exception raised for errors arising from bad RabbitMQ or message queue payloads."""

    def __init__(self, *, details: str = "Invalid or malformed payload."):
        super().__init__(message=details, status_code=422)


class UnsuccessfulAPIResponseError(AppError):
    """Exception raised when an external API responds with an error (e.g. 4xx/5xx)."""

    def __init__(
        self,
        *,
        details: str = "External API returned an unsuccessful response.",
        status_code: int = 502,
    ):
        super().__init__(message=details, status_code=status_code)  # Bad gateway


class InvalidAPIResponseError(AppError):
    """Exception raised when the structure or format of an API response is not as expected."""

    def __init__(
        self,
        *,
        details: str = "Received invalid response format from external API.",
        status_code: int = 502,
    ):
        super().__init__(message=details, status_code=status_code)


class StreamingError(AppError):
    """Exception raised for errors that occur during streaming operations."""

    def __init__(
        self,
        *,
        details: str = "An error occurred during streaming.",
        status_code=424,
    ):
        super().__init__(message=details, status_code=status_code)
