from logging import Logger, getLogger
from typing import Any, Dict, List, Optional, Tuple

from botocore.exceptions import BotoCoreError, ClientError
from mypy_boto3_s3.client import S3Client

from si_python_utils.errors.s3_errors import S3ClientError
from si_python_utils.utils.logging_utils import LogLevel

# pylint: disable=logging-fstring-interpolation


def get_s3_object(
    bucket_name: str,
    key: str,
    s3_client: S3Client,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> Dict[str, Any]:
    """
    Retrieve an object from an S3 bucket.

    Parameters:
        bucket_name (str): The name of the S3 bucket.
        key (str): The key (relative path from `bucket_name`) of the object to retrieve.
        s3_client (boto3.client): The S3 client to use for retrieval.

    Returns:
        Dict[str, Any]: The object retrieved from the S3 bucket.

    Raises:
        S3ClientError: If retrieval fails.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.log(
            level=log_level,
            msg=f"Retrieving object '{key}' from bucket '{bucket_name}'.",
        )

        s3_object: Dict[str, Any] = s3_client.get_object(Bucket=bucket_name, Key=key)

        logger.log(
            level=log_level,
            msg=f"Successfully retrieved object '{key}' from bucket '{bucket_name}'.",
        )

        return s3_object

    except (BotoCoreError, ClientError) as e:
        raise S3ClientError(
            details=f"Error retrieving object {bucket_name}/{key} from S3: {e}"
        ) from e

    except Exception as e:
        raise S3ClientError(
            details=f"Unexpected error retrieving object {bucket_name}/{key} from S3: {e}",
        ) from e


def list_s3_objects(
    bucket_name: str,
    prefix: str,
    s3_client: S3Client,
    list_all: bool,
    continuation_token: Optional[str] = None,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """
    List objects in an S3 folder.

    Parameters:
        bucket_name (str): The name of the S3 bucket.
        prefix (str): The prefix (folder path) of the objects to list.
        s3_client (boto3.client): The S3 client to use for listing objects.
        list_all (bool, optional): Flag to indicate whether to list all objects.
        continuation_token (str, optional): Token for paginated results.

    Returns:
        Tuple[List[Dict[str, Any]], Optional[str]]: A tuple containing the (partial) list of objects in the S3 folder, and the continuation token if partial list.

    Raises:
        S3ClientError: If listing fails.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.log(
            level=log_level,
            msg=f"Listing objects in bucket '{bucket_name}' with prefix '{prefix}'.",
        )

        prefix: str = (
            prefix.rstrip("/") + "/"
        )  # Ensure the prefix ends with a single '/'
        objects: List[Dict[str, Any]] = []
        next_token: Optional[str] = continuation_token

        while True:
            # List objects with the specified prefix
            list_args: Dict[str, str] = {"Bucket": bucket_name, "Prefix": prefix}

            # Add continuation token if provided for pagination
            if next_token:
                list_args["ContinuationToken"] = next_token

            response: Dict[str, Any] = s3_client.list_objects_v2(**list_args)
            content: List[Dict[str, Any]] = response.get("Contents", [])
            objects.extend(content)

            if not response.get("IsTruncated") or not list_all:
                logger.log(
                    log_level,
                    f"Listed objects in bucket '{bucket_name}' with prefix '{prefix}' - {len(objects)} objects found.",
                )
                return objects, response.get("NextContinuationToken")

            next_token = response.get("NextContinuationToken")

    except (BotoCoreError, ClientError) as e:
        raise S3ClientError(
            details=f"Error listing objects in bucket '{bucket_name}' with prefix '{prefix}': {e}"
        ) from e

    except Exception as e:
        raise S3ClientError(
            details=f"Unexpected listing objects in bucket '{bucket_name}' with prefix '{prefix}': {e}",
        ) from e


def get_all_s3_object_details(
    bucket_name: str,
    prefix: str,
    s3_client: S3Client,
    logger: Optional[Logger] = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve details of all objects in an S3 folder.

    Parameters:
        bucket_name (str): The name of the S3 bucket.
        prefix (str): The prefix (folder path) of the objects to retrieve details for.
        s3_client (boto3.client): The S3 client to use for retrieving object details.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing details of all objects in the S3 folder.

    Raises:
        S3ClientError: If retrieving object details fails.
    """
    logger = logger or getLogger(__name__)

    all_s3_objects: List[Dict[str, Any]]
    all_s3_objects, _ = list_s3_objects(
        bucket_name=bucket_name,
        prefix=prefix,
        s3_client=s3_client,
        list_all=True,
        logger=logger,
        log_level=LogLevel.DEBUG,
    )

    return all_s3_objects
