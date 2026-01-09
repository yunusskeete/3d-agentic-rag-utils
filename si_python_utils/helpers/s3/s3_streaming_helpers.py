"""
Module for handling the asynchronous streaming and writing of files from S3 to disk.

Functions:
- stream_write_file_to_disk: Asynchronously writes a file to disk based on the file request.
- stream_download_s3_object: Asynchronously downloads an S3 object in chunks.
"""

import base64
import os
import uuid
import zipfile
from io import BytesIO
from logging import Logger, getLogger
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

import botocore
import fastapi
from botocore.exceptions import ResponseStreamingError
from fastapi import BackgroundTasks
from mypy_boto3_s3.client import S3Client
from PIL import Image
from urllib3.exceptions import ReadTimeoutError as URLLib3ReadTimeoutError

from si_python_utils.errors.file_errors import FileHandlingError
from si_python_utils.errors.s3_errors import S3DownloadError
from si_python_utils.model_schemas.common import UrlLink
from si_python_utils.utils.file_utils import safe_remove_directory, safe_remove_file

from .s3_object_helpers import get_s3_object, list_s3_objects

# pylint: disable=logging-fstring-interpolation


async def stream_write_file_to_disk(
    file_request: UrlLink,
    file_name: str,
    key: str,
    bucket_name: str,
    s3_client: S3Client,
    background_tasks: BackgroundTasks,
    logger: Optional[Logger] = None,
) -> Path:
    """
    Asynchronously writes a file to disk based on the file request.

    Parameters:
        file_request (FileRequest): Object containing information about the requested file.
        file_name (str): A string representing the name of the file.
        key (str): ...
        bucket_name (str): ...
        s3_client (S3Client): The S3 client to use for retrieval. Defaults to the global S3_CLIENT.
        key (str): A string representing the key for the file in S3.
        background_tasks (BackgroundTasks): BackgroundTasks object for handling background tasks.

    Returns:
        Path: The Path object representing the temporary file path where the file is written.

    Raises:
        FileHandlingError: If an error occurs while writing the file to disk or creating the temporary file.
        S3ClientError: If an error occurs while retrieving the object from the S3 bucket.
        S3DownloadError: If an error occurs while downloading the file from S3.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.info(
            f"Stream write file to disk process started: ({file_request=}, {file_name=})"
        )
        temp_file_path: Path = Path(
            f"./tmp/storage/download_file/{uuid.uuid4()}/{file_name}"
        )
        temp_file_path.parent.mkdir(
            parents=True, exist_ok=True
        )  # Raises: PermissionsError, OSError, NotADirectoryError

        s3_object: Dict[str, Any] = get_s3_object(
            bucket_name=bucket_name, key=key, s3_client=s3_client, logger=logger
        )
        streaming_body: botocore.response.StreamingBody = s3_object["Body"]

        with open(temp_file_path, "wb") as f:
            f.write(
                streaming_body.read()  # Raises: URLLib3ReadTimeoutError, ResponseStreamingError
            )
        logger.info(
            f"Stream write file to disk process successfully completed: ({file_request=}, {file_name=})"
        )

        return temp_file_path

    except (PermissionError, OSError, NotADirectoryError) as e:
        raise FileHandlingError(
            file_path=temp_file_path, details=f"Error writing file to disk: {e}"
        ) from e

    except (URLLib3ReadTimeoutError, ResponseStreamingError) as e:
        raise S3DownloadError(
            file_key=f"{key=}, {file_name=}",
            details=f"Error stream downloading object from S3: {e}",
        ) from e

    finally:
        background_tasks.add_task(safe_remove_directory, temp_file_path.parent, logger)


async def stream_write_folder_to_disk(
    file_request: UrlLink,
    folder_name: str,
    prefix: str,
    bucket_name: str,
    s3_client: S3Client,
    background_tasks: BackgroundTasks,
    logger: Optional[Logger] = None,
) -> Path:
    """
    Asynchronously writes all files in a folder to disk based on the file request.

    Parameters:
        file_request (UrlLink): Object containing information about the requested folder.
        folder_name (str): A string representing the name of the folder.
        prefix (str): A string representing the prefix (folder path) for the files in S3.
        bucket_name (str): The name of the S3 bucket.
        s3_client (S3Client): The S3 client to use for retrieval. Defaults to the global S3_CLIENT.
        background_tasks (BackgroundTasks): BackgroundTasks object for handling background tasks.

    Returns:
        Path: The Path object representing the temporary zip file path where the files are written.

    Raises:
        FileHandlingError: If an error occurs while writing the files to disk or creating the temporary files.
        S3ClientError: If an error occurs while retrieving the objects from the S3 bucket.
        S3DownloadError: If an error occurs while downloading the files from S3.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.info(
            f"Stream write folder to disk process started: ({file_request=}, {folder_name=})"
        )
        temp_folder_path: Path = Path(
            f"./tmp/storage/download_folder/{uuid.uuid4()}/{folder_name}"
        )
        temp_folder_path.mkdir(
            parents=True, exist_ok=True
        )  # Raises: PermissionsError, OSError, NotADirectoryError

        # List all objects in the S3 folder
        s3_objects: List[Dict[str, Any]]
        s3_objects, _ = list_s3_objects(
            bucket_name=bucket_name,
            prefix=prefix,
            s3_client=s3_client,
            list_all=True,
            logger=logger,
        )

        # Download each file in the folder
        for s3_object in s3_objects:
            key: str = s3_object["Key"]
            relative_path: Path = Path(key).relative_to(prefix)
            file_path: Path = temp_folder_path / relative_path
            file_path.parent.mkdir(parents=True, exist_ok=True)

            s3_object_data: Dict[str, Any] = get_s3_object(
                bucket_name=bucket_name, key=key, s3_client=s3_client, logger=logger
            )
            streaming_body: botocore.response.StreamingBody = s3_object_data["Body"]

            with open(file_path, "wb") as f:
                f.write(
                    streaming_body.read()
                )  # Raises: URLLib3ReadTimeoutError, ResponseStreamingError

        # Create a zip file of the downloaded folder
        zip_file_path: Path = temp_folder_path.with_suffix(".zip")
        with zipfile.ZipFile(zip_file_path, "w") as zipf:
            for root, _, files in os.walk(temp_folder_path):
                for file in files:
                    file_path: Path = Path(root) / file
                    zipf.write(
                        file_path, arcname=file_path.relative_to(temp_folder_path)
                    )

        logger.info(
            f"Stream write folder to disk process successfully completed: ({file_request=}, {folder_name=})"
        )

        return zip_file_path

    except (PermissionError, OSError, NotADirectoryError) as e:
        raise FileHandlingError(
            file_path=f"{temp_folder_path=}, {zip_file_path=}",
            details=f"Error writing files to disk: {e}",
        ) from e

    except (URLLib3ReadTimeoutError, ResponseStreamingError) as e:
        raise S3DownloadError(
            file_key=f"{key=}, {file_path=}",
            details=f"Error stream downloading objects from S3: {e}",
        ) from e

    finally:
        background_tasks.add_task(safe_remove_file, zip_file_path, logger)
        background_tasks.add_task(
            safe_remove_directory, zip_file_path.with_suffix(""), logger
        )


def stream_download_s3_object(
    s3_object: Dict[str, Any],
    chunk_size_mb: int,
    max_retries: int,
    logger: Optional[Logger] = None,
) -> Iterator[bytes]:
    """
    Stream downloads an S3 object in chunks.

    Args:
        s3_object (Dict[str, Any]): The S3 object to download.
        chunk_size_mb (int): The size of each chunk in megabytes.
        max_retries (int): The maximum number of retries for streaming.
        logger (logging.Logger): The logger to use for logging.

    Yields:
        Iterator[bytes]: An iterator of bytes representing the chunks of the S3 object.

    Raises:
        S3DownloadError: If the maximum number of retries is reached.

    Notes:
        The function uses the `seek` method of the `StreamingBody` object to move the read position to the
        beginning of each chunk. It then reads the chunk from the `StreamingBody` object and yields it.
        If the chunk is empty, the function breaks out of the loop. If an exception occurs during the
        streaming process, the function retries up to the specified maximum number of retries. If the
        maximum number of retries is reached, the function logs an error and raises a `S3DownloadError`.
        Otherwise, the function logs a warning and continues the retry process.
    """
    logger = logger or getLogger(__name__)

    chunk_size: int = chunk_size_mb * 1024 * 1024  # Convert MB to bytes

    streaming_body: botocore.response.StreamingBody = s3_object["Body"]

    retries: int = 0
    chunk_position: int = 0

    while True:
        try:
            # Read the object in chunks (no need to seek)
            chunk = streaming_body.read(chunk_size)

            # If no more data is returned, stop the iteration
            if not chunk:
                break

            chunk_position += len(chunk)

            # Yield the chunk to be processed
            yield chunk

        except (URLLib3ReadTimeoutError, ResponseStreamingError) as e:
            retries += 1
            if retries >= max_retries:
                raise S3DownloadError(
                    file_key=s3_object["Key"],
                    details=f"Error stream downloading S3 object - max retries reached: ({max_retries=}) {e}",
                ) from e

            logger.warning(
                f"Retry stream downloading S3 object: (retry {retries}/{max_retries}, {chunk_position=}) {e}"
            )


def construct_pil_image_from_s3_object(
    s3_object: Dict[str, Any],
    chunk_size_mb: int,
    max_retries: int,
    logger: Optional[Logger] = None,
) -> Image.Image:
    """
    Constructs a PIL Image from a streamed S3 object.

    Args:
        s3_object (Dict[str, Any]): The S3 object to download.
        chunk_size_mb (int): The size of each chunk in megabytes.
        max_retries (int): The maximum number of retries for streaming.
        logger (logging.Logger): The logger to use for logging.

    Returns:
        Image.Image: The PIL image created from the streamed S3 object.
    """
    logger = logger or getLogger(__name__)

    # Initialize a BytesIO buffer to hold the streamed data
    img_data = BytesIO()

    # Stream the S3 object and write each chunk to the BytesIO buffer
    for chunk in stream_download_s3_object(
        s3_object=s3_object,
        chunk_size_mb=chunk_size_mb,
        max_retries=max_retries,
        logger=logger,
    ):
        img_data.write(chunk)

    # Seek to the beginning of the BytesIO buffer before creating the image
    img_data.seek(0)

    # Create a PIL image from the buffer
    img = Image.open(img_data)

    return img


def construct_base64_string_from_s3_object(
    s3_object: Dict[str, Any],
    chunk_size_mb: int,
    max_retries: int,
    logger: Optional[Logger] = None,
) -> str:
    """
    Constructs a Base64-encoded string from a streamed S3 object.

    Args:
        s3_object (Dict[str, Any]): The S3 object to download.
        chunk_size_mb (int): The size of each chunk in megabytes.
        max_retries (int): The maximum number of retries for streaming.
        logger (logging.Logger): The logger to use for logging.

    Returns:
        str: The Base64-encoded string created from the streamed S3 object.
    """
    logger = logger or getLogger(__name__)

    # Initialize a BytesIO buffer to hold the streamed data
    img_data = BytesIO()

    # Stream the S3 object and write each chunk to the BytesIO buffer
    for chunk in stream_download_s3_object(
        s3_object=s3_object,
        chunk_size_mb=chunk_size_mb,
        max_retries=max_retries,
        logger=logger,
    ):
        img_data.write(chunk)

    # Seek to the beginning of the BytesIO buffer before encoding
    img_data.seek(0)

    # Encode the buffer contents to base64
    base64_string = base64.b64encode(img_data.getvalue()).decode("utf-8")

    return base64_string


async def stream_s3_object_to_client(
    bucket_name: str,
    key: str,
    s3_client: S3Client,
    logger: Optional[Logger] = None,
    chunk_size: int = 4096,
) -> fastapi.responses.StreamingResponse:
    """
    Asynchronously streams an S3 object to the client.

    Parameters:
        bucket_name (str): The name of the S3 bucket.
        key (str): The key for the file in S3.
        s3_client (S3Client): The S3 client to use for retrieval.
        logger (Logger): Logger object for logging.
        chunk_size (int): The streaming chunk size.

    Returns:
        StreamingResponse: The response to stream the file to the client.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.info(f"Streaming S3 object to client started: ({bucket_name=}, {key=})")
        s3_object = get_s3_object(
            bucket_name=bucket_name, key=key, s3_client=s3_client, logger=logger
        )
        streaming_body: botocore.response.StreamingBody = s3_object["Body"]

        def iterfile() -> bytes:
            for chunk in iter(lambda: streaming_body.read(chunk_size), b""):
                yield chunk

        response = fastapi.responses.StreamingResponse(
            iterfile(), media_type="application/octet-stream"
        )
        response.headers["Content-Disposition"] = (
            f"attachment; filename={key.split('/')[-1]}"
        )
        return response

    except (URLLib3ReadTimeoutError, ResponseStreamingError) as e:
        raise S3DownloadError(
            file_key=key, details=f"Error stream downloading object from S3: {e}"
        ) from e

    except Exception as e:
        raise S3DownloadError(
            file_key=key, details=f"Unexpected error streaming object from S3: {e}"
        ) from e
