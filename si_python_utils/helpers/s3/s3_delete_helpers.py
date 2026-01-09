from logging import Logger, getLogger
from typing import Any, Dict, List, Optional

from botocore.exceptions import BotoCoreError, ClientError
from mypy_boto3_s3.client import S3Client

from si_python_utils.errors.s3_errors import S3DeleteError
from si_python_utils.model_schemas.storage import S3FileDeletion
from si_python_utils.utils.logging_utils import LogLevel

from .s3_object_helpers import list_s3_objects

# pylint: disable=logging-fstring-interpolation


def delete_object_with_key(
    file_deletion: S3FileDeletion,
    s3_client: S3Client,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> None:
    """
    Deletes an object in an S3 bucket using the specified key.

    Args:
        file_deletion (S3FileDeletion): Details of the object to delete.
        s3_client (S3Client): Boto3 S3 client for interacting with S3.
        bucket_name (str): Name of the S3 bucket.
        prefix (str): Prefix (folder path) of objects to delete.
        logger (logging.Logger): Logger for logging debug information.

    Returns:
        None

    Raises:
        S3DeleteError: If the object deletion fails.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.log(
            level=log_level,
            msg=f"Delete object process started: ({file_deletion=})",
        )

        file_key: str = file_deletion.file_key

        s3_client.delete_object(
            Bucket=file_deletion.destination.bucket_name, Key=file_key
        )

        logger.log(
            level=log_level,
            msg=f"Delete object process successfully completed: ({file_deletion=})",
        )

    except (BotoCoreError, ClientError) as e:
        raise S3DeleteError(
            file_key=file_key,
            details=f"Error during object deletion: ({file_deletion=}) {e}",
        ) from e

    except Exception as e:
        raise S3DeleteError(
            file_key=f"{file_deletion=}",
            details=f"Unexpected error during object deletion: {e}",
        ) from e


def delete_objects_with_prefix(
    s3_client: S3Client,
    bucket_name: str,
    prefix: str,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> None:
    """
    Deletes all objects in an S3 bucket under a specified prefix in batches.

    Args:
        s3_client (S3Client): Boto3 S3 client.
        bucket_name (str): Name of the S3 bucket.
        prefix (str): Prefix (folder path) of objects to delete.
        continuation_token (str, optional): Token for paginated results.

    Returns:
        None

    Raises:
        S3ClientError or S3DeleteError: If an error occurs during object listing or deletion.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.log(
            level=log_level,
            msg=f"Delete folder with prefix process started: ({prefix=}, {bucket_name=})",
        )

        s3_objects: List[Dict[str, Any]]
        s3_objects, _ = list_s3_objects(
            bucket_name=bucket_name,
            prefix=prefix,
            s3_client=s3_client,
            list_all=True,
            logger=logger,
            log_level=LogLevel.DEBUG,
        )
        total_objects: int = len(s3_objects)

        preview_keys: List[str] = [obj["Key"] for obj in s3_objects]
        logger.debug(f"Preview of {total_objects} keys to be deleted: {preview_keys})")

        # If no objects are found, return
        if not s3_objects:
            logger.log(
                level=log_level,
                msg=f"(Delete folder with prefix process) No objects found: ({prefix=}, {bucket_name=}).",
            )
            return

        MAX_DELETE_BATCH_SIZE: int = 1000
        total_batches: int = (
            total_objects + MAX_DELETE_BATCH_SIZE - 1
        ) // MAX_DELETE_BATCH_SIZE
        logger.log(
            level=log_level,
            msg=f"Preparing to delete {total_objects} objects in {total_batches} batch(es) from '{bucket_name}/{prefix}'.",
        )

        for batch_index, object_global_index in enumerate(
            range(0, len(s3_objects), MAX_DELETE_BATCH_SIZE), start=1
        ):
            # Index to the next batch
            batch: List[Dict[str, Any]] = s3_objects[
                object_global_index : object_global_index + MAX_DELETE_BATCH_SIZE
            ]

            # Prepare the batch for deletion
            delete_files: Dict[str, List[Any]] = {
                "Objects": [{"Key": obj["Key"]} for obj in batch]
            }

            # Delete the objects
            s3_client.delete_objects(Bucket=bucket_name, Delete=delete_files)

            batch_preview_keys: List[str] = [obj["Key"] for obj in batch[:3]]
            logger.debug(
                f"Deleted batch {batch_index}/{total_batches} ({len(batch)} objects) from {bucket_name}/{prefix}. Preview keys: {batch_preview_keys})"
            )

        logger.log(
            level=log_level,
            msg=f"Delete folder with prefix process successfully completed: ({prefix=}, {bucket_name=}).",
        )

    except (BotoCoreError, ClientError) as e:
        raise S3DeleteError(
            file_key=f"{bucket_name}/{prefix}",
            details=f"Error during folder deletion: ({prefix=}, {bucket_name=}) {e}",
        ) from e

    except Exception as e:
        raise S3DeleteError(
            file_key=f"{bucket_name}/{prefix}",
            details=f"Unexpected error during folder deletion: {e}",
        ) from e


def delete_folder_from_s3(
    bucket_name: str,
    folder_path: str,
    s3_client: S3Client,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> None:
    """
    Deletes a folder and its contents from S3 given the bucket name and folder URL.

    Args:
        bucket_name (str): The name of the S3 bucket.
        folder_path (str): The relative path of the S3 folder to delete.
        s3_client (S3Client): The boto3 S3 client.
        logger (logging.Logger): The logger instance for logging information.

    Raises:
        S3ClientError or S3DeleteError: If an error occurs during object listing or deletion.
    """
    logger = logger or getLogger(__name__)

    # Ensure the prefix ends with '/'
    if not folder_path.endswith("/"):
        folder_path += "/"

    logger.log(level=log_level, msg=f"Deleting folder with path: {folder_path}")

    # Start the deletion process
    delete_objects_with_prefix(
        logger=logger,
        s3_client=s3_client,
        bucket_name=bucket_name,
        prefix=folder_path,
        log_level=log_level,
    )

    logger.log(
        level=log_level, msg=f"Completed deleting all folders with path: {folder_path}"
    )
