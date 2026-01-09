from .base import AppError


class DeadClientError(AppError):
    """Raised when the Weaviate client is dead or unresponsive."""

    def __init__(
        self,
        *,
        details: str = "Weaviate client is unresponsive or terminated.",
        status_code: int = 503,
    ):
        super().__init__(
            message=f"Dead Weaviate client error. Details: {details}",
            status_code=status_code,
        )


class ClientNotReadyError(AppError):
    """Raised when the Weaviate client is not ready."""

    def __init__(
        self,
        *,
        details: str = "Weaviate client is not ready to handle requests.",
        status_code: int = 503,
    ):
        super().__init__(
            message=f"Weaviate client readiness error. Details: {details}",
            status_code=status_code,
        )


class WeaviateClientError(AppError):
    """Raised for general Weaviate client errors."""

    def __init__(
        self,
        *,
        details: str = "General Weaviate client error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Weaviate client error. Details: {details}",
            status_code=status_code,
        )


class WeaviateQueryError(AppError):
    """Raised when a query to Weaviate fails."""

    def __init__(
        self,
        *,
        details: str = "Unknown Weaviate database query error.",
        status_code: int = 503,
    ):
        super().__init__(
            message=f"Weaviate database query error. Details: {details}",
            status_code=status_code,
        )


class CollectionNotFoundError(AppError):
    """Raised when a specified collection is not found in Weaviate."""

    def __init__(
        self,
        *,
        collection_name: str,
        status_code: int = 404,
    ):
        super().__init__(
            message=f"Weaviate collection '{collection_name}' not found.",
            status_code=status_code,
        )


class DatabaseInsertError(AppError):
    """Raised when a data insert into Weaviate fails."""

    def __init__(
        self,
        *,
        details: str = "Unknown Weaviate database insert error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Weaviate database insert error. Details: {details}",
            status_code=status_code,
        )


class DatabaseReferenceError(AppError):
    """Raised when a data reference insert into Weaviate fails."""

    def __init__(
        self,
        *,
        details: str = "Unknown Weaviate database reference error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Weaviate database reference error. Details: {details}",
            status_code=status_code,
        )


class DatabaseDeletionError(AppError):
    """Raised when a data deletion from Weaviate fails."""

    def __init__(
        self,
        *,
        details: str = "Unknown Weaviate database deletion error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Weaviate database deletion error. Details: {details}",
            status_code=status_code,
        )


class ImageEmbeddingError(AppError):
    """Raised when an error occurs during image embedding."""

    def __init__(
        self,
        *,
        details: str = "Error occurred during image embedding.",
        status_code: int = 500,
    ):
        super().__init__(
            message=f"Image embedding error. Details: {details}",
            status_code=status_code,
        )


class TextEmbeddingError(AppError):
    """Raised when an error occurs during text embedding."""

    def __init__(
        self,
        *,
        details: str = "Error occurred during text embedding.",
        status_code: int = 500,
    ):
        super().__init__(
            message=f"Text embedding error. Details: {details}",
            status_code=status_code,
        )


class AverageEmbeddingError(AppError):
    """Raised when an error occurs during average embedding."""

    def __init__(
        self,
        *,
        details: str = "Error occurred during average embedding.",
        status_code: int = 500,
    ):
        super().__init__(
            message=f"Average embedding error. Details: {details}",
            status_code=status_code,
        )
