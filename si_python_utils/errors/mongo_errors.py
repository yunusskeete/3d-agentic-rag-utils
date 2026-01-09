from .base import AppError


class DocumentNotFoundError(AppError):
    """Raised when a MongoDB document cannot be found."""

    def __init__(
        self,
        *,  # Enforce keyword arguments (not positional arguments)
        document_id: str,
        status_code: int = 404,
    ):
        super().__init__(
            message=f"Document with ID '{document_id}' not found.",
            status_code=status_code,
        )


class DocumentRetrievalError(AppError):
    """Raised when a MongoDB document retrieval operation fails."""

    def __init__(
        self,
        *,  # Enforce keyword arguments (not positional arguments)
        document_id: str,
        details: str = "Unknown MongoDB retrieval error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Failed to retrieve document with ID '{document_id}'. Details: {details}",
            status_code=status_code,
        )


class DocumentInsertionError(AppError):
    """Raised when a MongoDB insertion fails."""

    def __init__(
        self,
        *,  # Enforce keyword arguments (not positional arguments)
        details: str = "Unknown MongoDB insertion error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Failed to insert document into MongoDB. Details: {details}",
            status_code=status_code,
        )


class DocumentDeletionError(AppError):
    """Raised when a MongoDB deletion fails."""

    def __init__(
        self,
        *,  # Enforce keyword arguments (not positional arguments)
        document_id: str,
        details: str = "Unknown MongoDB deletion error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Failed to delete document with ID '{document_id}'. Details: {details}",
            status_code=status_code,
        )
