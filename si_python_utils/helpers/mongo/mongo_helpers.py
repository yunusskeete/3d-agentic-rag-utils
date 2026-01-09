"""
Mongo helper functions.

This module contains helper functions for interacting with MongoDB.

Functions:
    retrieve_document_in_mongodb: Retrieves a document from MongoDB.
    retrieve_documents_in_mongodb: Retrieves documents from MongoDB.
    insert_document_in_mongodb: Inserts a document into MongoDB.
    update_document_in_mongodb: Updates a document in MongoDB.
    delete_document_in_mongodb: Deletes a document in MongoDB.
"""

from enum import Enum
from logging import Logger, getLogger
from typing import Any, Dict, List, Optional, Union

import pymongo

from si_python_utils.errors.mongo_errors import (
    DocumentDeletionError,
    DocumentInsertionError,
    DocumentNotFoundError,
    DocumentRetrievalError,
)
from si_python_utils.utils.datetime_utils import get_current_datetime
from si_python_utils.utils.logging_utils import LogLevel


class MongoComparisonOperator(str, Enum):
    EQUAL = "$eq"
    NOT_EQUAL = "$ne"
    GREATER_THAN = "$gt"
    GREATER_THAN_OR_EQUAL = "$gte"
    LESS_THAN = "$lt"
    LESS_THAN_OR_EQUAL = "$lte"
    IN_LIST = "$in"
    NOT_IN_LIST = "$nin"


class MongoUpdateOperator(str, Enum):
    INCREMENT = "$inc"
    MIN = "$min"
    MAX = "$max"
    MULTIPLY = "$mul"
    SET = "$set"


def build_mongo_filter_criteria(
    filter_key: Optional[str],
    filter_operator: Optional[MongoComparisonOperator],
    filter_values: Optional[Union[str, List[str]]],
    logger: Optional[Logger] = None,
) -> Dict[str, Dict[str, Any]]:
    """
    Constructs a MongoDB filter criteria dictionary.

    Returns a valid Mongo filter if values are provided,
    or a query that returns an empty cursor if values are empty or missing.
    """
    logger = logger or getLogger(__name__)

    if filter_values and filter_key and filter_operator:
        return {filter_key: {filter_operator.value: filter_values}}

    logger.warning(
        msg=f"Attempting to retrieve documents from library with empty filter values, this will yield an empty cursor: ({filter_key=})."
    )

    # If filter values is empty, return empty cursor by perform a query that returns no results
    # (i.e. return a filter criteria with an impossible condition)
    return {"_id": {"$exists": False}}


def stringify_bson_object_id(
    document: Optional[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    """
    Converts a BSON object ID to a string.

    Args:
        document (Dict[str, Any]): The BSON object ID to convert.

    Returns:
        Dict[str, Any]: The converted BSON object ID.
    """
    if document and "_id" in document:
        document["_id"] = str(document["_id"])

    return document


def remove_datetime_field_from_document(document: Dict[str, Any]) -> Dict[str, Any]:
    """
    Removes the datetime field from a document.

    Args:
        document (Dict[str, Any]): The document to remove the datetime field from.

    Returns:
        Dict[str, Any]: The document without the datetime field.
    """
    if "datetime" in document:
        del document["datetime"]

    return document


def remove_library_id_field_from_document(document: Dict[str, Any]) -> Dict[str, Any]:
    """
    Removes the library id field from a document.

    Args:
        document (Dict[str, Any]): The document to remove the library id field from.

    Returns:
        Dict[str, Any]: The document without the library id field.
    """
    if "_id" in document:
        del document["_id"]

    return document


def parse_document_dict(document: Dict[str, Any]) -> Dict[str, Any]:
    """
    Converts a dictionary to a document.

    Args:
        document (Dict[str, Any]): The dictionary to convert.

    Returns:
        Dict[str, Any]: The converted document.
    """
    return remove_library_id_field_from_document(
        remove_datetime_field_from_document(document)
    )


def retrieve_document_in_mongodb(
    filter_criteria: Dict[str, Any],
    collection: pymongo.collection.Collection,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> Dict[str, Any]:
    """
    Retrieves a document from MongoDB based on the provided file UID and filter criteria.

    Args:
        filter_criteria (Dict[str, Any]): The filter criteria to identify the document to retrieve.
        collection (pymongo.collection.Collection): The MongoDB collection to retrieve the document from.
        logger (logging.Logger): The logger object for logging information.
        log_level (Literal[logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL, logging.FATAL], optional): The log level for logging messages. Defaults to logging.INFO.

    Returns:
        (Dict[str, Any]): The retrieved document.

    Raises:
        DocumentRetrievalError: If the document cannot be retrieved from MongoDB.
        DocumentNotFoundError: If the document is not found in MongoDB.
    """
    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Retrieve document in MongoDB process started: ({filter_criteria=})",
    )

    try:
        document: Optional[Dict[str, Any]] = collection.find_one(filter_criteria)

    except Exception as e:
        info: str = f"Error retrieving document in MongoDB: ({filter_criteria=}) {e}"
        logger.error(info)
        raise DocumentRetrievalError(
            document_id=f"{filter_criteria=}", details=info
        ) from e

    if document is None:
        raise DocumentNotFoundError(
            document_id=f"{filter_criteria=}",
        )

    logger.log(
        level=log_level,
        msg=f"Retrieve document in MongoDB process successfully completed: ({filter_criteria=})",
    )

    return document


def retrieve_documents_in_mongodb(
    filter_key: str,
    filter_values: Union[Any, List[Any]],
    filter_operator: MongoComparisonOperator,
    collection: pymongo.collection.Collection,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> pymongo.cursor.Cursor:
    """
    Retrieves documents from MongoDB based on the provided filter criteria.

    Args:
        filter_key (str): The key to use for the filter.
        filter_values (Union[Any, List[Any]]): The values to use for the filter. Instead of a single value, create a single-element list.
        filter_operator (Literal[$eq, $gt, $gte, $in, $lt, $lte, $ne, $nin]): The operator to use for the filter. (For more information, see https://www.mongodb.com/docs/manual/reference/operator/query/)
        collection (pymongo.collection.Collection): The MongoDB collection to from which to retrieve the documents.
        logger (logging.Logger): The logger object for logging information.
        log_level (Literal[logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL, logging.FATAL], optional): The log level for logging messages. Defaults to logging.INFO.

    Returns:
        pymongo.cursor.Cursor: The retrieved documents cursor.

    Raises:
        DocumentRetrievalError: If the documents cannot be retrieved from MongoDB.
    """
    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Retrieve documents in MongoDB process started: ({filter_key=}, {filter_values=})",
    )

    if not filter_key:
        raise DocumentRetrievalError(
            document_id=f"{filter_key=}, {filter_values=}",
            details=f"Attempting to retrieve documents from library, invalid (empty) filter key received: ({filter_key=}).",
            status_code=400,
        )

    filter_criteria: Dict[str, Dict[str, Any]] = build_mongo_filter_criteria(
        filter_key=filter_key,
        filter_operator=filter_operator,
        filter_values=filter_values,
    )

    logger.log(
        level=log_level,
        msg=f"Attempting to retrieve documents in MongoDB with: {filter_criteria=}",
    )

    try:
        results_documents_cursor: pymongo.cursor.Cursor = collection.find(
            filter_criteria
        )

        logger.log(
            level=log_level,
            msg=f"Retrieve documents in MongoDB process completed: ({filter_key=}, {filter_values=})",
        )

        return results_documents_cursor

    except Exception as e:
        logger.log(
            level=log_level,
            msg=f"Retrieve documents in MongoDB process failed: ({filter_key=}, {filter_values=})",
        )
        raise DocumentRetrievalError(
            document_id=f"{filter_key=}, {filter_values=}",
            details=f"Retrieve documents in MongoDB process failed: ({filter_key=}, {filter_values=}) - {e}",
            status_code=424,
        ) from e


def insert_document_in_mongodb(
    document: Dict[str, Any],
    collection: pymongo.collection.Collection,
    logger: Optional[Logger] = None,
    file_uid: Optional[str] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> str:
    """
    Inserts a document into MongoDB.

    Args:
        file_uid (str): The unique identifier of the file.
        document (Dict[str, Any]): The document to be inserted into MongoDB.
        collection (pymongo.collection.Collection): The MongoDB collection to insert the document into.
        logger (logging.Logger): The logger object for logging information.
        log_level (Literal[logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL, logging.FATAL], optional): The log level for logging messages. Defaults to logging.INFO.

    Returns:
        str: The ID of the inserted document.

    Raises:
        DocumentInsertionError: If the document cannot be inserted into MongoDB.
    """
    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Insert document in MongoDB process started: ({file_uid=})",
    )

    try:
        result: pymongo.results.InsertOneResult = collection.insert_one(
            {**document, "datetime": get_current_datetime(string=True)}
        )

    except Exception as e:
        info: str = f"Error inserting document in MongoDB: ({file_uid=}) {e}"
        logger.error(info)

        if isinstance(e, pymongo.errors.DuplicateKeyError):
            raise DocumentInsertionError(details=info, status_code=409) from e

        raise DocumentInsertionError(details=info, status_code=424) from e

    if not result.acknowledged:
        raise DocumentInsertionError(
            details=f"Failed to insert document into MongoDB: (result not acknowledged, {file_uid=})",
            status_code=424,
        )

    logger.log(
        level=log_level,
        msg=f"Insert document in MongoDB process successfully completed: ({file_uid=})",
    )

    return str(result.inserted_id)


def update_document_in_mongodb(
    filter_criteria: Dict[str, Dict[str, Any]],
    update_data: Dict[str, Any],
    collection: pymongo.collection.Collection,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> str:
    """
    Updates a document in MongoDB based on the provided filter criteria and update data.

    Parameters:
        filter_criteria (Dict[str, Dict[str, Any]]): The filter criteria to identify the document to update. (For more information, see https://www.mongodb.com/docs/manual/reference/operator/update/)
        update_data (Dict[str, Any]): The data to update in the document.
        collection (pymongo.collection.Collection): The MongoDB collection from which to update the document.
        logger (logging.Logger): The logger object for logging information.
        log_level (Literal[logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL, logging.FATAL], optional): The log level for logging messages. Defaults to logging.INFO.

    Returns:
        str: The library ID of the upserted document.

    Raises:
        DocumentInsertionError: If there is an error updating the document in MongoDB.
        DocumentNotFoundError: If the document to update does not exist in MongoDB.
    """
    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Update document in MongoDB process started: ({filter_criteria=})",
    )

    try:
        # Update a single document that matches the filter
        result: pymongo.results.UpdateResult = collection.update_one(
            filter=filter_criteria, update=update_data, upsert=False
        )

    except Exception as e:
        info: str = f"Error updating document in MongoDB: ({filter_criteria=}) {e}"
        logger.error(info)
        raise DocumentInsertionError(details=info, status_code=424) from e

    if not result.matched_count:
        info: str = (
            f"Attempted to update a document that does not exist: ({filter_criteria=})"
        )
        logger.error(info)
        raise DocumentNotFoundError(document_id=f"{filter_criteria=}", status_code=404)

    # NOTE:
    # "$addToSet" will only update if the value is not already in the array
    # "$pull" and "$pullAll" will only update if the value is in the array
    # Thus, we define the edge cases of success in which `result.modified_count` is 0
    if (
        all(key not in update_data for key in ["$addToSet", "$pull", "$pullAll"])
        and result.modified_count == 0
    ):
        info: str = f"Attempted document update was unsuccessful: ({filter_criteria=})"
        logger.error(info)
        raise DocumentInsertionError(details=info, status_code=424)

    logger.log(
        level=log_level,
        msg=f"Update document in MongoDB process successfully completed: ({filter_criteria=})",
    )

    return str(result.upserted_id)


def update_documents_in_mongodb(
    filter_criteria: Dict[str, Dict[str, Any]],
    update_data: Dict[str, Any],
    collection: pymongo.collection.Collection,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> Optional[str]:
    """
    Updates documents in MongoDB based on the provided file UID and update data.

    Parameters:
        filter_criteria (Dict[str, Dict[str, Any]]): The filter criteria to identify the document to update. (For more information, see https://www.mongodb.com/docs/manual/reference/operator/update/)
        update_data (Dict[str, Any]): The data to update in the document.
        collection (pymongo.collection.Collection): The MongoDB collection from which to update the document.
        logger (logging.Logger): The logger object for logging information.
        log_level (Literal[logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL, logging.FATAL], optional): The log level for logging messages. Defaults to logging.INFO.

    Returns:
        Optional[str]: The library ID of the upserted document (if new document created) or None (if document already exists).

    Raises:
        DocumentInsertionError: If there is an error updating the document in MongoDB.
        DocumentNotFoundError: If the document to update does not exist in MongoDB.
    """
    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Update documents in MongoDB process started: ({filter_criteria=})",
    )

    try:
        # Update all of the documents that match the filter
        result: pymongo.results.UpdateResult = collection.update_many(
            filter=filter_criteria, update=update_data, upsert=False
        )

    except Exception as e:
        info: str = f"Error updating documents in MongoDB: ({filter_criteria=}) {e}"
        logger.error(info)
        raise DocumentInsertionError(details=info, status_code=424) from e

    if not result.matched_count:
        info: str = (
            f"Attempted to update documents that does not exist: ({filter_criteria=})"
        )
        logger.error(info)
        raise DocumentNotFoundError(document_id=f"{filter_criteria=}", status_code=404)

    # NOTE:
    # "$addToSet" will only update if the value is not already in the array
    # "$pull" and "$pullAll" will only update if the value is in the array
    # Thus, we define the edge cases of success in which `result.modified_count` is 0
    if (
        all(key not in update_data for key in ["$addToSet", "$pull", "$pullAll"])
        and result.modified_count == 0
    ):
        info: str = f"Attempted documents update was unsuccessful: ({filter_criteria=})"
        logger.error(info)
        raise DocumentInsertionError(details=info, status_code=424)

    logger.log(
        level=log_level,
        msg=f"Update documents in MongoDB process successfully completed: ({filter_criteria=})",
    )

    return str(result.upserted_id)


def delete_document_in_mongodb(
    file_uid: str,
    filter_criteria: Dict[str, Any],
    collection: pymongo.collection.Collection,
    logger: Optional[Logger] = None,
    log_level: LogLevel = LogLevel.INFO,
) -> None:
    """
    Deletes a document from MongoDB based on the provided file UID and filter criteria.

    Args:
        file_uid (str): The unique identifier of the file to delete.
        filter_criteria (Dict[str, Any]): The filter criteria to identify the document to delete.
        collection (pymongo.collection.Collection): The MongoDB collection from which to delete the document.
        logger (logging.Logger): The logger object for logging information.
        log_level (Literal[logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL, logging.FATAL], optional): The log level for logging messages. Defaults to logging.INFO.

    Returns:
        None

    Raises:
        DocumentInsertionError: If there is an error deleting the document in MongoDB.
        DocumentNotFoundError: If the document to delete does not exist in MongoDB.
    """
    database_name: str = collection.database.name
    collection_name: str = collection.name

    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Delete document in MongoDB process started: ({file_uid=}, {database_name=}, {collection_name=})",
    )

    if collection.count_documents(filter_criteria) == 0:
        info: str = (
            f"File not found while deleting document in MongoDB: ({file_uid=}, {database_name=}, {collection_name=})"
        )
        logger.error(info)
        raise DocumentNotFoundError(document_id=f"{file_uid=}, {filter_criteria=}")

    try:
        result: pymongo.results.DeleteResult = collection.delete_one(filter_criteria)

    except Exception as e:
        info: str = (
            f"Error deleting document in MongoDB: ({file_uid=}, {database_name=}, {collection_name=}) {e}"
        )
        logger.error(info)
        raise DocumentDeletionError(
            document_id=f"{file_uid=}, {filter_criteria=}", details=info
        ) from e

    if result.deleted_count != 1:
        raise DocumentDeletionError(
            document_id=f"{file_uid=}",
            details=f"File not deleted ({file_uid=}, {filter_criteria=})",
        )

    logger.log(
        level=log_level,
        msg=f"Delete document in MongoDB process successfully completed: ({file_uid=}, {database_name=}, {collection_name=})",
    )

    return
