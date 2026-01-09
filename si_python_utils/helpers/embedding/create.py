"""
This module provides functions to handle batch insert operations with retry logic.

Functions:
    handle_buffer(objects_buffer, collection, batch_buffer_size, max_retries, logger=None):
        Handle a buffer of DataObject instances,
        inserting them into the collection if the buffer size limit is reached.

    _insert_with_retries(objects_buffer, collection, max_retries, logger):
        Attempt to insert objects into the database, with retry logic for failures.

    _attempt_insert_and_return_unsuccessful_objects(objects_buffer, collection, logger):
        Attempt to insert objects into the database. Returns a list of unsuccessful objects.

    _extract_unsuccessful_objects_to_retry(objects_buffer, batch_objects_return, logger):
        Extracts unsuccessful objects from a batch insert operation.

    _handle_max_retries_reached(objects_buffer, exception, logger):
        Handle the situation when the maximum number of retries is reached.
"""

from logging import Logger, getLogger
from typing import Dict, List, Optional

import weaviate
from weaviate.classes.data import DataObject
from weaviate.collections.classes.batch import BatchObjectReturn, ErrorObject
from weaviate.exceptions import (
    WeaviateBatchError,
    WeaviateBatchValidationError,
    WeaviateInsertInvalidPropertyError,
    WeaviateInsertManyAllFailedError,
)

from si_python_utils.errors.weaviate_errors import DatabaseInsertError

# pylint: disable=logging-fstring-interpolation


def handle_buffer(
    objects_buffer: List[DataObject],
    collection: weaviate.collections.Collection,
    batch_buffer_size: int,
    max_retries: int,
    logger: Optional[Logger] = None,
) -> List[DataObject]:
    """
    Handle buffer of DataObject instances,
    inserting them into the collection if the buffer size limit is reached.

    Args:
        objects_buffer (List[DataObject]): The buffer of data objects to be handled.
        collection (weaviate.collections.Collection): The collection to insert data objects into.
        batch_buffer_size (int): The size limit of the buffer before insertion is triggered.
        max_retries (int): The maximum number of retries for failed insertions.
        logger (logging.Logger): Logger for logging.

    Returns:
        List[DataObject]: The remaining objects in the buffer after processing.

    Raises:
        DatabaseInsertError: If the maximum number of retries is reached.
    """
    logger = logger or getLogger(__name__)

    # Check if the buffer is full
    if len(objects_buffer) >= batch_buffer_size:
        logger.info(
            "Batch buffer limit (%s) exceeded inserting buffer objects to database",
            batch_buffer_size,
        )

        objects_buffer = _insert_with_retries(
            objects_buffer, collection, max_retries, logger
        )  # Raises DatabaseInsertError

    return objects_buffer


def _insert_with_retries(
    objects_buffer: List[DataObject],
    collection: weaviate.collections.Collection,
    max_retries: int,
    logger: Optional[Logger] = None,
) -> List[DataObject]:
    """
    Attempt to insert objects into the database, with retry logic for failures.

    Args:
        objects_buffer (List[DataObject]): The buffer of data objects to be inserted.
        collection (weaviate.collections.Collection): The collection to insert data objects into.
        max_retries (int): The maximum number of retries for failed insertions.
        logger (logging.Logger): Logger for logging.

    Returns:
        List[DataObject]: The remaining objects in the buffer after processing.

    Raises:
        DatabaseInsertError: If the maximum number of retries is reached.
    """
    logger = logger or getLogger(__name__)

    retry_count: int = 0
    while retry_count < max_retries:
        try:
            unsuccessful_objects: List[DataObject] = (
                _attempt_insert_and_return_unsuccessful_objects(
                    objects_buffer, collection, logger
                )  # Raises WeaviateBatchError, WeaviateInsertInvalidPropertyError, WeaviateInsertManyAllFailedError
            )

            return unsuccessful_objects

        except (
            WeaviateBatchError,
            WeaviateBatchValidationError,
            WeaviateInsertInvalidPropertyError,
            WeaviateInsertManyAllFailedError,
        ) as e:
            logger.error(f"Insert many objects exception: {e}")

            retry_count += 1

            if retry_count >= max_retries:
                _handle_max_retries_reached(
                    objects_buffer, e, logger
                )  # Raises DatabaseInsertError

    return []


def _attempt_insert_and_return_unsuccessful_objects(
    objects_buffer: List[DataObject],
    collection: weaviate.collections.Collection,
    logger: Optional[Logger] = None,
) -> List[DataObject]:
    """
    Attempt to insert objects into the database. Returns a list of unsuccessful objects.

    Args:
        objects_buffer (List[DataObject]): The buffer of data objects to be inserted.
        collection (weaviate.collections.Collection): The collection to insert data objects into.
        logger (logging.Logger): Logger for logging.

    Returns:
        List[DataObject]: The remaining objects in the buffer after processing.

    Raises:
        weaviate.exceptions.WeaviateBatchError: If any unexpected error occurs during the batch operation.
        weaviate.exceptions.WeaviateInsertInvalidPropertyError: If a property is invalid. I.e., has name id or vector, which are reserved.
        weaviate.exceptions.WeaviateInsertManyAllFailedError: If every object in the batch fails to be inserted. The exception message contains details about the failure.
    """
    logger = logger or getLogger(__name__)

    # Insert into the database
    batch_objects_return: BatchObjectReturn = collection.data.insert_many(
        objects_buffer
    )

    if batch_objects_return.has_errors:
        unsuccessful_objects_to_retry: List[DataObject] = (
            _extract_unsuccessful_objects_to_retry(
                objects_buffer, batch_objects_return, logger
            )
        )

        logger.info(
            f"{len(unsuccessful_objects_to_retry)} unsuccessful objects to retry"
        )

        return unsuccessful_objects_to_retry

    logger.info(
        f"Successfully inserted {len(objects_buffer)} buffer objects into the database"
    )

    return []


def _extract_unsuccessful_objects_to_retry(
    objects_buffer: List[DataObject],
    batch_objects_return: BatchObjectReturn,
    logger: Optional[Logger] = None,
) -> List[DataObject]:
    """
    Handle errors from a batch insert operation.

    Args:
        objects_buffer (List[DataObject]): The data objects that were attempted to be inserted.
        batch_objects_return (BatchObjectReturn): The return object from the batch insert operation.
        logger (logging.Logger): Logger for logging.

    Returns:
        List[DataObject]: The remaining objects in the buffer after processing.
    """
    logger = logger or getLogger(__name__)

    errors: Dict[int, ErrorObject] = batch_objects_return.errors
    logger.warning(f"Failed to upload {len(errors)} objects")

    # Collect unsuccessful UIDs for retry
    unsuccessful_uids: List[str] = [
        error_object.original_uuid for error_object in errors.values()
    ]
    remaining_objects: List[DataObject] = [
        obj for obj in objects_buffer if obj.uuid in unsuccessful_uids
    ]

    logger.info(f"Retrying {len(remaining_objects)} failed objects")

    return remaining_objects


def _handle_max_retries_reached(
    objects_buffer: List[DataObject],
    exception: Exception,
    logger: Optional[Logger] = None,
) -> None:
    """
    Handle the situation when the maximum number of retries is reached.

    Args:
        objects_buffer (List[DataObject]): The buffer of data objects that failed to be inserted.
        exception (Exception): The exception that caused the failure.
        logger (logging.Logger): Logger for logging.

    Raises:
        DatabaseInsertError: Custom error indicating failure to insert objects.
    """
    logger = logger or getLogger(__name__)

    failed_uids: List[str] = [obj.uuid for obj in objects_buffer]

    logger.error(
        f"Max retries reached. Failing {len(objects_buffer)} objects: {failed_uids}"
    )

    raise DatabaseInsertError(
        details=f"Insert many objects exception: {exception}, <unsuccessful inserts>: {failed_uids}"
    ) from exception
