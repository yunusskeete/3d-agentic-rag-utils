"""
This module provides functions for querying a Weaviate vector database.

Functions:
    perform_near_vector_search(description, embedding, collection, num_items_returned,
                               return_metadata, logger)
        Asynchronously queries the Weaviate collection (in a separate thread) for objects similar
        to the given embedding.

    metadata_return_to_dict(metadata)
        Converts a MetadataReturn object to a dictionary.

    response_object_to_dict(response_object)
        Converts a Weaviate response object to a dictionary.
"""

import asyncio
from dataclasses import asdict
from logging import Logger, getLogger
from typing import Any, Dict, List, Optional, Tuple

import weaviate
import weaviate.classes as wvc
from pydantic import ConfigDict
from weaviate.collections.classes.internal import MetadataReturn, QueryReturn

from si_python_utils.errors.weaviate_errors import WeaviateQueryError
from si_python_utils.model_schemas.common import StrictBaseModel
from si_python_utils.utils.datetime_utils import serialize_datetime


class NearVectorQueryArgs(StrictBaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    embedding: List[float]
    collection: weaviate.collections.Collection
    num_items_returned: int
    include_vector: bool
    filters: Optional[weaviate.collections.classes.filters._FilterValue]
    description: Optional[str]
    target_vector: Optional[str]
    return_metadata: Optional[wvc.query.MetadataQuery]


async def perform_near_vector_search(
    embedding: List[float],
    collection: weaviate.collections.Collection,
    num_items_returned: int,
    include_vector: bool = False,
    filters: Optional[weaviate.collections.classes.filters._FilterValue] = None,
    description: Optional[str] = None,
    target_vector: Optional[str] = None,
    return_metadata: Optional[wvc.query.MetadataQuery] = None,
    logger: Optional[Logger] = None,
) -> Tuple[Optional[str], List[Any]]:
    """
    Perform a near vector search in a Weaviate collection asynchronously.

    This function queries the Weaviate collection for objects similar to the given embedding
    and retrieves a specified number of object returns. The search is performed asynchronously
    using `asyncio.to_thread` to run the blocking `near_vector` method in a separate thread.

    Args:
        embedding (List[float]): The embedding vector to use for the near vector search.
        collection (Collection): The Weaviate collection to search within.
        num_items_returned (int): The number of items to return from the search.
        include_vector (bool): Flag indicating whether to include the vector in the search results.
        filters (Optional[FilterValue]): Filters to apply to the search.
        description (Optional[str]): A description of the search query for logging purposes.
        target_vector (Optional[str]): The named vector to use. Defaults to None.
        return_metadata (wvc.query.MetadataQuery): Flag indicating whether to return metadata in the search results.

    Returns:
        Tuple[Optional[str], List[Any]]: A tuple containing the (description if provided else `None`) and a list of return
        objects found in the search.

    Raises:
        WeaviateQueryError: If there is an error performing the near vector search in Weaviate.
        ValidationError: If the provided arguments are invalid.
    """
    logger = logger or getLogger(__name__)

    # Validate arguments
    NearVectorQueryArgs(
        embedding=embedding,
        collection=collection,
        num_items_returned=num_items_returned,
        include_vector=include_vector,
        filters=filters,
        description=description,
        target_vector=target_vector,
        return_metadata=return_metadata,
    )

    try:
        logger.info(
            f"Querying Weaviate for: {description=}"
            if description
            else "Performing near-vector search"
        )

        response: QueryReturn = await asyncio.to_thread(
            collection.query.near_vector,
            near_vector=embedding,
            target_vector=target_vector,
            limit=num_items_returned,
            return_metadata=return_metadata,
            filters=filters,
            include_vector=include_vector,
        )

        return description, response.objects

    except Exception as e:
        raise WeaviateQueryError(
            details=f"Error performing near-vector search in Weaviate: {e}"
        ) from e


def metadata_return_to_dict(
    metadata: MetadataReturn,
) -> Dict[str, Any]:
    """
    Converts a MetadataReturn object to a dictionary, ensuring all fields are JSON serializable.

    This function converts an instance of the MetadataReturn class into a dictionary,
    serializing any datetime fields to ISO 8601 string format.

    Args:
        metadata (MetadataReturn): An instance of the MetadataReturn class.

    Returns:
        Dict[str, Any]: A dictionary representation of the MetadataReturn instance
                        with all fields JSON serializable.
    """
    metadata_dict: Dict[str, Any] = asdict(metadata)

    if metadata.creation_time:
        metadata_dict["creation_time"] = serialize_datetime(metadata.creation_time)
    if metadata.last_update_time:
        metadata_dict["last_update_time"] = serialize_datetime(
            metadata.last_update_time
        )

    return metadata_dict


def response_object_to_dict(
    response_object: weaviate.collections.classes.internal.Object,
) -> Dict[str, Any]:
    """
    Converts a Weaviate response object to a dictionary,
    ensuring UUID and metadata fields are properly serialized.

    This function converts an instance of a Weaviate response object into a dictionary,
    ensuring the UUID is converted to a string and the metadata fields are JSON serializable.

    Args:
        response_object (weaviate.collections.classes.internal.Object): A Weaviate response object.

    Returns:
        Dict[str, Any]: A dictionary representation of the response object with the UUID
                        as a string and metadata fields properly serialized.
    """
    obj_dict = response_object.__dict__

    obj_dict["uuid"] = str(obj_dict["uuid"])
    obj_dict["metadata"] = metadata_return_to_dict(obj_dict["metadata"])

    return obj_dict
