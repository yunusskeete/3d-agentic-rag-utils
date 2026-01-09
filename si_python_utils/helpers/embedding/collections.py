"""
This module provides functions to interact with collections within a Weaviate vector database
including creation, validation and retrieval.

Functions:
    create_collection(client, collection_name, description_property_name="description",
                      dataset_uid_property_name="datasetUID", logger=None):
        Creates a collection in a Weaviate vector database with a given configuration.

    _retrieve_collection(client, collection_name, logger=None, log_level=LogLevel.DEBUG):
        Retrieve a collection from a Weaviate client.

    _validate_collection(client, collection_name, logger=None, log_level=LogLevel.DEBUG):
        Validate the existence of a collection in a Weaviate client.

    retrieve_and_validate_collection(client, collection_name, logger=None, log_level=LogLevel.DEBUG):
        Retrieve and validate a collection from a Weaviate client.
"""

from logging import Logger, getLogger
from typing import Dict, List, Optional, Union

import weaviate
import weaviate.classes as wvc
import weaviate.classes.config as wc
from weaviate import WeaviateClient
from weaviate.collections.classes.config_vectorizers import Multi2VecField

from si_python_utils.errors.request_errors import BadRequestError
from si_python_utils.errors.weaviate_errors import (
    CollectionNotFoundError,
    WeaviateClientError,
)
from si_python_utils.utils.logging_utils import LogLevel


def create_collection(
    client: WeaviateClient,
    collection_name: str,
    include_filter_properties: bool = False,
    named_vector_names: Optional[List[str]] = None,
    vectorise_images: bool = False,
    vectorise_texts: bool = False,
) -> weaviate.collections.Collection:
    """
    Creates a collection in a Weaviate vector database with a given configuration.

    This function creates a Weaviate collection (also known as a "class") in a Weaviate vector
    database. The specific configuration depends on the `configure_upload_collection` parameter.
    If `False`, a vector-only collection is created; if `True`, a data upload collection with
    Multi2Vec-CLIP configurations is created.

    Parameters
    ----------
    client : WeaviateClient
        The Weaviate client used to interact with the Weaviate server.
    collection_name : str
        The name of the collection to be created in Weaviate.

    Returns
    -------
    weaviate.collections.Collection
        The created Weaviate collection with specified properties and configurations.

    Raises
    ------
    weaviate.exceptions.WeaviateBaseError
        If there's an error during collection creation or configuration.

    Notes
    -----
    - The `collection_name` parameter specifies the name of the new Weaviate collection.
    - When `configure_upload_collection` is `False`, the collection includes text-based properties
      like 'description' and 'datasetUID',
      with HNSW for vector indexing using COSINE distance metric.
    - When `configure_upload_collection` is `True`, the collection is designed for Multi2Vec-CLIP,
      including image-based property 'image' and text-based properties, with specific vectorizer
      configurations for image and text.
    """
    assert (
        not named_vector_names  # if named vectors, vectorise_images AND vectorise_texts must be False
        or not (vectorise_images or vectorise_texts)
    ), "Named vectors and vectorisation not yet supported"

    properties: List[weaviate.classes.config.Property] = [
        wc.Property(
            name="description",
            data_type=wc.DataType.TEXT,
            description="Description of image",
        ),
        wc.Property(
            name="datasetUID",
            data_type=wc.DataType.TEXT,
            description="The asset Unique ID from the asset library",
        ),
    ]

    if include_filter_properties:
        properties.extend(
            [
                wc.Property(
                    name="fileType",
                    data_type=wc.DataType.TEXT,
                    description="The asset file type",
                ),
                # wc.Property(
                #     name="category",
                #     data_type=wc.DataType.TEXT,
                #     description="The asset category",
                # ),
                # wc.Property(
                #     name="subCategory",
                #     data_type=wc.DataType.TEXT,
                #     description="The asset subcatergory",
                # ),
                # wc.Property(
                #     name="subSubCategory",
                #     data_type=wc.DataType.TEXT,
                #     description="The asset subsubcatergory",
                # ),
                # wc.Property(
                #     name="brand",
                #     data_type=wc.DataType.TEXT,
                #     description="The asset brand name",
                # ),
                # wc.Property(
                #     name="partition",
                #     data_type=wc.DataType.TEXT,
                #     description="The asset library partition containing the asset",
                # ),
                # wc.Property(
                #     name="price",
                #     data_type=wc.DataType.NUMBER,
                #     description="The current purchase price of the asset (currency-dependent)",
                # ),
                # wc.Property(
                #     name="currency",
                #     data_type=wc.DataType.TEXT,
                #     description="The currency for the asset purchase price",
                # ),
                # wc.Property(
                #     name="isAvailableToPurchase",
                #     data_type=wc.DataType.BOOL,
                #     description="A flag to detail whether the asset is available to purchase (geographic zome dependent)",
                # ),
                # wc.Property(
                #     name="geographicAvailability",
                #     data_type=wc.DataType.TEXT_ARRAY,
                #     description="The geographic zones the asset is available to purchas in",
                # ),
                wc.Property(
                    name="colours",
                    data_type=wc.DataType.TEXT_ARRAY,
                    description="The common names of the colours the asset contains/comes in",
                ),
                wc.Property(
                    name="materialCommonNames",
                    data_type=wc.DataType.TEXT_ARRAY,
                    description="The common names of the materials the asset contains/comes in",
                ),
                wc.Property(
                    name="height",
                    data_type=wc.DataType.NUMBER,
                    description="The height of the object (z)",
                ),
                wc.Property(
                    name="width",
                    data_type=wc.DataType.NUMBER,
                    description="The width of the object (x)",
                ),
                wc.Property(
                    name="depth",
                    data_type=wc.DataType.NUMBER,
                    description="The depth of the object (y)",
                ),
                # wc.Property(
                #     name="furnitureTag",
                #     data_type=wc.DataType.TEXT_ARRAY,
                #     description="The furniture tag(s) for the asset (used for filtering)",
                # ),
                # wc.Property(
                #     name="textureTag",
                #     data_type=wc.DataType.TEXT_ARRAY,
                #     description="The texture tag(s) for the asset (used for filtering)",
                # ),
                # wc.Property(
                #     name="materialTag",
                #     data_type=wc.DataType.TEXT_ARRAY,
                #     description="The material tag(s) for the asset (used for filtering)",
                # ),
            ]
        )

    # Initialize vectoriser fields helper dictionary
    fields: Dict[str, List[Multi2VecField]] = {}

    if vectorise_images:  # Defaults to False
        fields["image_fields"] = Multi2VecField(name="image")
    if vectorise_texts:  # Defaults to False
        fields["text_fields"] = Multi2VecField(name="description")

    # Configure vectorizer based on fields helper dictionary
    vectorizer_config: Union[
        weaviate.classes.config.Configure.Vectorizer,
        List[weaviate.classes.config.Configure.NamedVectors],
    ] = (
        wvc.config.Configure.Vectorizer.multi2vec_clip(**fields)
        if fields
        else (
            [
                wvc.config.Configure.NamedVectors.none(name=named_vector_name)
                for named_vector_name in named_vector_names
            ]
            if named_vector_names
            else wvc.config.Configure.Vectorizer.none()  # Default vectoriser
        )
    )

    vector_index_config: Optional[weaviate.classes.config.Configure.VectorIndex] = (
        wvc.config.Configure.VectorIndex.hnsw(
            distance_metric=wvc.config.VectorDistances.COSINE
        )
        if not named_vector_names
        else None
    )

    return client.collections.create(
        collection_name,
        description=(
            "A vector-only multi2vec asset collection"
            if not any([vectorise_images, vectorise_texts])
            else "A multi2vec asset collection"
        ),
        properties=properties,
        vectorizer_config=vectorizer_config,
        vector_index_config=vector_index_config,
    )


def _retreive_collection(
    client: weaviate.WeaviateClient,
    collection_name: str,
    logger: Optional[Logger] = None,
    log_level=LogLevel.DEBUG,
) -> weaviate.collections.Collection:
    """
    Retrieve a collection from a Weaviate client.

    This function retrieves the specified collection from the given Weaviate client.
    The process is logged at the specified log level using the provided logger.

    Args:
        client (weaviate.WeaviateClient): The Weaviate client used to retrieve the collection.
        collection_name (str): The name of the collection to retrieve.
        logger (Optional[logging.Logger]): Optional logger for logging the process. If not provided,
                                           a default logger will be used.
        log_level (int): The logging level to use for logging messages. Default is `logging.DEBUG`.

    Returns:
        weaviate.collections.Collection: The retrieved collection.

    Raises:
        weaviate.WeaviateInvalidInputError: If the input parameters for `client.collections.get()` are invalid.
        weaviate.exceptions.InvalidDataModelException: If the data model is not a valid data model, i.e., it is not a dict nor a TypedDict.
        weaviate.exceptions.WeaviateClosedClientError: If the Weaviate client is closed.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.log(
            level=log_level,
            msg=f"Retrieve collection process started for: {collection_name=}",
        )

        collection: weaviate.collections.Collection = client.collections.get(
            collection_name
        )  # Raises WeaviateInvalidInputError, InvalidDataModelException
        logger.log(
            level=log_level,
            msg=f"Retrieve collection process successfully completed for: {collection_name=}",
        )

        return collection

    except (
        weaviate.exceptions.WeaviateInvalidInputError,
        weaviate.exceptions.InvalidDataModelException,
    ) as e:
        raise BadRequestError(
            details=f"Failed to retrieve collection: {collection_name=}. Error: {e}"
        ) from e


def _validate_collection(
    client: weaviate.WeaviateClient,
    collection_name: str,
    logger: Optional[Logger] = None,
    log_level=LogLevel.DEBUG,
) -> None:
    """
    Validate the existence of a collection in a Weaviate client.

    This function checks whether the specified collection exists in the given Weaviate client.
    If the collection does not exist, it raises a `CollectionNotFoundError`.
    The process is logged at the specified log level using the provided logger.

    Args:
        client (weaviate.WeaviateClient): The Weaviate client used to validate the collection.
        collection_name (str): The name of the collection to validate.
        logger (Optional[logging.Logger]): Optional logger for logging the process. If not provided,
                                           a default logger will be used.
        log_level (int): The logging level to use for logging messages. Default is `logging.DEBUG`.

    Raises:
        CollectionNotFoundError: If the collection does not exist in the Weaviate client.
        BadRequestError: If the input parameters for `client.collections.exists()` (`collection_name`) are invalid.
        WeaviateClientError: If there is a connection error with the Weaviate client.
        weaviate.exceptions.WeaviateClosedClientError: If the Weaviate client is closed.
    """
    try:
        logger = logger or getLogger(__name__)

        logger.log(
            level=log_level,
            msg=f"Collection validation process started for: {collection_name=}",
        )

        if not client.collections.exists(collection_name):
            raise CollectionNotFoundError(collection_name=collection_name)

        logger.log(
            level=log_level,
            msg=f"Collection validation process successfully completed for: {collection_name=}",
        )

    except weaviate.exceptions.WeaviateInvalidInputError as e:
        raise BadRequestError(
            details=f"Failed to validate collection: {collection_name=}. Error: {e}"
        ) from e

    except (
        weaviate.exceptions.WeaviateConnectionError,
        weaviate.exceptions.UnexpectedStatusCodeError,
        weaviate.exceptions.WeaviateClosedClientError,
    ) as e:
        raise WeaviateClientError(
            details=f"Failed to validate collection: {collection_name=}. Error: {e}"
        ) from e


def retrieve_and_validate_collection(
    client: weaviate.WeaviateClient,
    collection_name: str,
    logger: Optional[Logger] = None,
    log_level=LogLevel.DEBUG,
) -> weaviate.collections.Collection:
    """
    Retrieve and validate a collection from a Weaviate client.

    This function retrieves a collection from the specified Weaviate client and validates it.
    The process is logged at the specified log level using the provided logger.

    Args:
        client (weaviate.WeaviateClient): The Weaviate client used to retrieve the collection.
        collection_name (str): The name of the collection to retrieve and validate.
        logger (Optional[logging.Logger]): Optional logger for logging the process. If not provided,
                                           a default logger will be used.
        log_level (int): The logging level to use for logging messages. Default is `logging.DEBUG`.

    Returns:
        weaviate.collections.Collection: The retrieved collection.

    Raises:
        BadRequestError: If the `collection_name` is invalid.
        CollectionNotFoundError: If the collection does not exist in the Weaviate client.
        WeaviateClientError: If there is a connection error with the Weaviate client.
    """
    logger = logger or getLogger(__name__)

    logger.log(
        level=log_level,
        msg=f"Retrieve and validate collection process started for: {collection_name=}",
    )

    collection: weaviate.collections.Collection = _retreive_collection(
        client=client,
        collection_name=collection_name,
        logger=logger,
        log_level=log_level,
    )  # Raises BadRequestError(AppError)

    _validate_collection(
        client=client,
        collection_name=collection_name,
        logger=logger,
        log_level=log_level,
    )  # Raises BadRequestError(AppError), CollectionNotFoundError(AppError), WeaviateClientError(AppError)

    logger.log(
        level=log_level,
        msg=f"Retrieve and validate collection process successfully completed for: {collection_name=}",
    )

    return collection
