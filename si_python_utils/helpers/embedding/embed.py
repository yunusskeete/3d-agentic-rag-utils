import uuid
from enum import Enum
from logging import Logger, getLogger
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from weaviate.classes.data import DataObject
from weaviate.util import get_valid_uuid

from si_python_utils.errors import log_and_raise
from si_python_utils.errors.request_errors import BadRequestError
from si_python_utils.helpers.requests.inference_service_clients import (
    BLIPServiceClient,
    CLIPServiceClient,
    METAPEServiceClient,
)
from si_python_utils.model_schemas.vectors import VectorEmbedImagesRequest


class EmbeddingProviders(Enum):
    BLIP = "blip"
    CLIP = "clip"
    META_PE = "meta_perception_encoder"


EMBEDDING_PROVIDERS: List[str] = [provider.value for provider in EmbeddingProviders]


class NamedVectors(Enum):
    DEFAULT = "default"
    BLIP = "blip"
    CLIP = "clip"
    META_PE = "meta_perception_encoder"


class EmbeddingClientEndpoint(Enum):
    BLIP = "blip"
    CLIP = "clip"
    META_PE = "meta_perception_encoder"


def handle_embedding(
    embed_payload: Any,
    embedding_provider: str,
    embedding_client_endpoints: Dict[
        EmbeddingClientEndpoint, Callable[..., List[List[float]]]
    ],
) -> Tuple[List[List[float]], str]:
    """
    Returns:
        embeddings: List[List[float]]
        target_vector: str

    Raises:
        UnsuccessfulAPIResponseError
        InvalidAPIResponseError
    """
    # Compute embeddings for all images at once
    if embedding_provider == EmbeddingProviders.BLIP.value:
        embeddings: List[List[float]] = embedding_client_endpoints[
            EmbeddingClientEndpoint.BLIP
        ](
            embed_payload
        )  # Raises UnsuccessfulAPIResponseError(AppError), InvalidAPIResponseError(AppError)
        target_vector: str = NamedVectors.BLIP

    elif embedding_provider == EmbeddingProviders.CLIP.value:
        embeddings: List[List[float]] = embedding_client_endpoints[
            EmbeddingClientEndpoint.CLIP
        ](
            embed_payload
        )  # Raises UnsuccessfulAPIResponseError(AppError), InvalidAPIResponseError(AppError)
        target_vector: str = NamedVectors.CLIP

    elif embedding_provider == EmbeddingProviders.META_PE.value:
        embeddings: List[List[float]] = embedding_client_endpoints[
            EmbeddingClientEndpoint.META_PE
        ](
            embed_payload
        )  # Raises UnsuccessfulAPIResponseError(AppError), InvalidAPIResponseError(AppError)
        target_vector: str = NamedVectors.META_PE

    else:
        return log_and_raise(
            error=BadRequestError(
                details=f"Embedding provider must be one of: {EMBEDDING_PROVIDERS}"
            )
        )

    return embeddings, target_vector


def handle_image_embedding(
    embed_images_request: VectorEmbedImagesRequest,
    embedding_provider: str,
    logger: Optional[Logger] = None,
) -> Tuple[List[List[float]], str]:
    """
    Returns:
        image_embeddings: List[List[float]]
        target_vector: str

    Raises:
        UnsuccessfulAPIResponseError
        InvalidAPIResponseError
    """
    logger = logger or getLogger(__name__)

    # Compute embeddings for all images at once
    logger.info("Computing embeddings for all images")

    blip_client: BLIPServiceClient = BLIPServiceClient()
    clip_client: CLIPServiceClient = CLIPServiceClient()
    meta_pe_client: METAPEServiceClient = METAPEServiceClient()

    embedding_client_endpoints: Dict[
        EmbeddingClientEndpoint, Callable[..., List[List[float]]]
    ] = {
        EmbeddingClientEndpoint.BLIP: blip_client.embed_images,
        EmbeddingClientEndpoint.CLIP: clip_client.embed_images,
        EmbeddingClientEndpoint.META_PE: meta_pe_client.embed_images,
    }

    images_embeddings, target_vector = handle_embedding(
        embed_payload=embed_images_request.image_files.images,
        embedding_provider=embedding_provider,
        embedding_client_endpoints=embedding_client_endpoints,
    )  # Raises UnsuccessfulAPIResponseError(AppError), InvalidAPIResponseError(AppError)

    return images_embeddings, target_vector


def handle_text_embedding(
    embed_texts: List[str],
    embedding_provider: str,
    logger: Optional[Logger] = None,
) -> Tuple[List[List[float]], str]:
    """
    Returns:
        texts_embeddings: List[List[float]]
        target_vector: str

    Raises:
        UnsuccessfulAPIResponseError
        InvalidAPIResponseError
    """
    logger = logger or getLogger(__name__)

    # Compute embeddings for all texts at once
    logger.info("Computing embeddings for all texts")

    blip_client: BLIPServiceClient = BLIPServiceClient()
    clip_client: CLIPServiceClient = CLIPServiceClient()
    meta_pe_client: METAPEServiceClient = METAPEServiceClient()

    embedding_client_endpoints: Dict[
        EmbeddingClientEndpoint, Callable[..., List[List[float]]]
    ] = {
        EmbeddingClientEndpoint.BLIP: blip_client.embed_texts,
        EmbeddingClientEndpoint.CLIP: clip_client.embed_texts,
        EmbeddingClientEndpoint.META_PE: meta_pe_client.embed_texts,
    }

    texts_embeddings, target_vector = handle_embedding(
        embed_payload=embed_texts,
        embedding_provider=embedding_provider,
        embedding_client_endpoints=embedding_client_endpoints,
    )  # Raises UnsuccessfulAPIResponseError(AppError), InvalidAPIResponseError(AppError)

    return texts_embeddings, target_vector


def construct_objects_buffer_from_image_embeddings(
    images_embeddings: List[List[float]],
    named_vector: Optional[str] = None,
    properties: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """
    Returns:
        objects_buffer: List[DataObject]
    """
    objects_buffer: List[Dict[str, Any]] = []

    image_embedding: List[float]
    for image_embedding in images_embeddings:
        image_id: str = get_valid_uuid(uuid.uuid4())

        vector: Union[List[float], Dict[str, List[float]]] = (
            {
                named_vector: image_embedding,
            }
            if named_vector
            else image_embedding
        )

        image_data_object: DataObject = DataObject(
            properties=properties,
            vector=vector,
            uuid=image_id,
        )

        objects_buffer.append(image_data_object)

    return objects_buffer
