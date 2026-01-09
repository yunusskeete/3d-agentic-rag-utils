from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

from boto3.s3.transfer import TransferConfig
from botocore.exceptions import BotoCoreError, ClientError
from mypy_boto3_s3.client import S3Client

from si_python_utils.configs.s3_config import get_s3_transfer_config
from si_python_utils.errors.s3_errors import S3UploadError
from si_python_utils.model_schemas.storage import FileUpload
from si_python_utils.utils.file_utils import safe_remove_file
from si_python_utils.utils.logging_utils import LogLevel

# pylint: disable=logging-fstring-interpolation


def multipart_upload(
    file_path: str,
    bucket_name: str,
    key_prefix: str,
    s3_client: S3Client,
    region: str,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
    transfer_config: Optional[TransferConfig] = None,
) -> str:
    """To be deprecated since upload_file works for small and large files"""
    # TODO: Make async
    logger = logger or getLogger(__name__)

    logger.log(level=log_level, msg=f"Initiating multipart upload for file {file_path}")

    transfer_config = transfer_config or TransferConfig(
        **get_s3_transfer_config().model_dump(mode="json")
    )

    try:
        s3_client.upload_file(
            file_path, bucket_name, key_prefix, Config=transfer_config
        )
        upload_file_url: str = (
            f"https://{bucket_name}.s3.{region}.amazonaws.com/{file_path}"
        )
        logger.log(
            level=log_level,
            msg=f"Completed multipart upload: {upload_file_url=}, {file_path=}",
        )

        return upload_file_url

    except (BotoCoreError, ClientError) as e:
        raise S3UploadError(
            file_key=key_prefix,
            details=f"Error during multipart file upload ({bucket_name}/{key_prefix}): {e}",
        ) from e

    except Exception as e:
        raise S3UploadError(
            file_key=key_prefix,
            details=f"Unexpected error during multipart file upload ({bucket_name}/{key_prefix}): {e}",
        ) from e


def perform_file_upload(
    file_path: str,
    bucket_name: str,
    key_prefix: str,
    s3_client: S3Client,
    region: str,
    transfer_config: Optional[TransferConfig] = None,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> str:
    """
    Uploads a file to an S3 bucket using the specified configuration for multipart uploads.

    This function uploads a file from the local file system to an Amazon S3 bucket. It uses multipart
    uploads if the file size exceeds the specified multipart threshold. The upload is performed using
    the provided S3 client and logger.

    Args:
        file_path (str): The local path of the file to be uploaded.
        bucket_name (str): The name of the S3 bucket to upload the file to.
        key_prefix (str): The S3 key (path) including the file name for the uploaded file in the S3 bucket.
        s3_client (S3Client): The Boto3 S3 client object used for the upload.
        region (str): The AWS region where the S3 bucket is located.
        logger (logging.Logger): Logger object for logging information and errors.
        log_level (LogLevel], optional): The log level for logging messages. Defaults to LogLevel.INFO.

    Returns:
        str: The object URL of the uploaded file in the S3 bucket.

    Raises:
        S3UploadError: If the file upload fails.
    """
    logger = logger or getLogger(__name__)

    logger.log(level=log_level, msg=f"Initiating upload (file={key_prefix})")

    transfer_config = transfer_config or TransferConfig(
        **get_s3_transfer_config().model_dump(mode="json")
    )

    try:
        s3_client.upload_file(
            Filename=file_path,
            Bucket=bucket_name,
            Key=key_prefix,
            Config=transfer_config,
        )
        upload_file_object_url: str = (
            f"https://{bucket_name}.s3.{region}.amazonaws.com/{key_prefix}"
        )
        logger.log(
            level=log_level,
            msg=f"Completed multipart upload: {upload_file_object_url=}, {key_prefix=}",
        )

        return upload_file_object_url

    except (BotoCoreError, ClientError) as e:
        raise S3UploadError(
            file_key=key_prefix,
            details=f"Error during file upload ({bucket_name}/{key_prefix}): {e}",
        ) from e

    except Exception as e:
        raise S3UploadError(
            file_key=key_prefix,
            details=f"Unexpected error during file upload ({bucket_name}/{key_prefix}): {e}",
        ) from e


def upload_file(
    file_path: str,
    bucket_name: str,
    key_prefix: str,
    s3_client: S3Client,
    region: str,
    transfer_config: Optional[TransferConfig] = None,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> str:
    """
    Uploads a file to an S3 bucket using the specified configuration for multipart uploads.

    This function uploads a file from the local file system to an Amazon S3 bucket. It uses multipart
    uploads if the file size exceeds the specified multipart threshold. The upload is performed using
    the provided S3 client and logger.

    Args:
        file_path (str): The local path of the file to be uploaded.
        bucket_name (str): The name of the S3 bucket to upload the file to.
        key_prefix (str): The S3 key (path) including the filename for the uploaded file in the S3 bucket.
        s3_client (S3Client): The Boto3 S3 client object used for the upload.
        region (str): The AWS region where the S3 bucket is located.

    Returns:
        str: The URL of the uploaded file in the S3 bucket.

    Raises:
        Exception: If the file upload fails, an exception is raised with an error message.
    """
    logger = logger or getLogger(__name__)

    logger.log(level=log_level, msg=f"Initiating upload for file {key_prefix}")

    transfer_config = transfer_config or TransferConfig(
        **get_s3_transfer_config().model_dump(mode="json")
    )

    try:
        s3_client.upload_file(
            file_path, bucket_name, key_prefix, Config=transfer_config
        )
        upload_file_url: str = (
            f"https://{bucket_name}.s3.{region}.amazonaws.com/{key_prefix}"
        )
        logger.log(
            level=log_level,
            msg=f"Completed multipart upload: {upload_file_url=}, {key_prefix=}",
        )

        return upload_file_url

    except (BotoCoreError, ClientError) as e:
        raise S3UploadError(
            file_key=key_prefix,
            details=f"Error during file upload ({bucket_name}/{key_prefix}): {e}",
        ) from e

    except Exception as e:
        raise S3UploadError(
            file_key=key_prefix,
            details=f"Unexpected error during file upload ({bucket_name}/{key_prefix}): {e}",
        ) from e


def handle_file_upload(
    temp_folder_path: Path,
    file_upload: FileUpload,
    s3_client: S3Client,
    bucket_name: str,
    prefix: str,
    region: str,
    logger: Optional[Logger] = None,
) -> str:
    """
    Handles the file upload process for FileUpload objects.

    Args:
        temp_folder_path (Path): The path to the temporary folder where the file will be saved.
        file_upload (FileUpload): The FileUpload object containing the file details.
        s3_client (S3Client): The S3 client used for uploading the file.
        bucket_name (str): The name of the S3 bucket where the file will be uploaded.
        prefix (str): The prefix for the S3 key (path) where the file will be uploaded.
        region (str): The AWS region where the S3 bucket is located.

    Returns:
        str: The URL of the uploaded file in the S3 bucket.

    Raises:
        S3UploadError: If the file upload fails.
    """
    logger = logger or getLogger(__name__)

    temp_folder_path.mkdir(parents=True, exist_ok=True)

    temp_file_path: Path = (
        temp_folder_path / (file_upload.file_details.filename)
    ).resolve()

    temp_file_path.write_bytes(file_upload.file_content.get_content_bytes())

    upload_file_object_url: str = perform_file_upload(
        file_path=str(temp_file_path),
        bucket_name=bucket_name,
        key_prefix=prefix,
        s3_client=s3_client,
        region=region,
        logger=logger,
    )  # Raises S3UploadError

    safe_remove_file(file_path=temp_file_path, logger=logger)

    return upload_file_object_url
