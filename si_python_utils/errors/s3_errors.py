from .base import AppError


class S3DownloadError(AppError):
    """Raised when downloading from Amazon S3 fails."""

    def __init__(
        self,
        *,
        file_key: str,
        details: str = "Unknown S3 download error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Failed to download file '{file_key}' from S3. Details: {details}",
            status_code=status_code,
        )


class S3UploadError(AppError):
    """Raised when uploading to Amazon S3 fails."""

    def __init__(
        self,
        *,
        file_key: str,
        details: str = "Unknown S3 upload error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Failed to upload file '{file_key}' to S3. Details: {details}",
            status_code=status_code,
        )


class S3DeleteError(AppError):
    """Raised when deleting from Amazon S3 fails."""

    def __init__(
        self,
        *,
        file_key: str,
        details: str = "Unknown S3 deletion error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"Failed to delete file '{file_key}' from S3. Details: {details}",
            status_code=status_code,
        )


class S3ClientError(AppError):
    """Raised when a client-related error occurs in S3."""

    def __init__(
        self,
        *,
        details: str = "Unknown S3 client error.",
        status_code: int = 424,
    ):
        super().__init__(
            message=f"S3 client error occurred. Details: {details}",
            status_code=status_code,
        )


class S3NotFoundError(AppError):
    """Raised when a file is not found in S3."""

    def __init__(
        self,
        *,
        file_key: str,
        status_code: int = 404,
    ):
        super().__init__(
            message=f"File '{file_key}' not found in S3.",
            status_code=status_code,
        )
