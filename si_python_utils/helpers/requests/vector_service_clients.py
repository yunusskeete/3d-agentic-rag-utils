from logging import Logger, getLogger
from typing import Any, Dict, List, Optional

from si_python_utils.configs.weaviate_config import (
    VectorServiceConfig,
    get_vector_service_config,
)
from si_python_utils.helpers.embedding.embed import EmbeddingProviders
from si_python_utils.model_schemas.vectors import (
    NearImagesRequest,
    NearTextsRequest,
    NearVectorRequest,
    VectorAddObjectReferencesRequest,
    VectorEmbedImagesRequest,
    VectorInsertObjectRequest,
)


class VectorServiceClient:
    def __init__(
        self,
        config: Optional[VectorServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_vector_service_config()
        self.logger = logger or getLogger(__name__)

    def embed_images(self, embed_images_request: VectorEmbedImagesRequest) -> List[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_images.post_json(
            embed_images_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def embed_images_individually(
        self, embed_images_request: VectorEmbedImagesRequest
    ) -> List[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_images_individually.post_json(
            embed_images_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def near_text(
        self,
        text: str,
        collection_name: str,
        embedding_provider: EmbeddingProviders,
        num_items_returned: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        query_params: Dict[str, Any] = dict(
            description=text,
            collection_name=collection_name,
            embedding_provider=embedding_provider.value,
        )
        if num_items_returned is not None:
            query_params["num_items_returned"] = num_items_returned

        return self.config.near_text.get(query_params=query_params, logger=self.logger)

    def near_texts(
        self,
        near_texts_request: NearTextsRequest,
    ) -> List[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.near_texts.post_json(
            near_texts_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def near_images(
        self,
        near_images_request: NearImagesRequest,
    ) -> List[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.near_images.post_json(
            near_images_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def near_vector(
        self,
        near_vector_request: NearVectorRequest,
    ) -> List[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.near_vector.post_json(
            near_vector_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def insert_object(
        self,
        insert_object_request: VectorInsertObjectRequest,
    ) -> None:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.insert_object.post_json(
            insert_object_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def get_object(
        self,
        object_id: str,
        collection_name: str,
        include_vector: Optional[bool] = None,
    ) -> Dict[str, Any]:
        query_params: Dict[str, Any] = dict(
            object_id=object_id,
            collection_name=collection_name,
        )
        if include_vector is not None:
            query_params["include_vector"] = include_vector

        return self.config.get_object.get(query_params=query_params, logger=self.logger)

    def get_objects(
        self,
        object_ids: List[str],
        collection_name: str,
        include_vector: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        query_params: Dict[str, Any] = dict(
            object_ids=object_ids,
            collection_name=collection_name,
        )
        if include_vector is not None:
            query_params["include_vector"] = include_vector

        return self.config.get_objects.get(
            query_params=query_params, logger=self.logger
        )

    def get_object_vector(
        self,
        object_id: str,
        collection_name: str,
        named_vector: Optional[str] = None,
        all_vectors: Optional[bool] = None,
    ) -> List[float]:
        query_params: Dict[str, Any] = dict(
            object_id=object_id,
            collection_name=collection_name,
        )
        if named_vector is not None:
            query_params["named_vector"] = named_vector
        if all_vectors is not None:
            query_params["all_vectors"] = all_vectors

        return self.config.get_object_vector.get(
            query_params=query_params, logger=self.logger
        )

    def get_objects_vectors(
        self,
        object_ids: List[str],
        collection_name: str,
        named_vector: Optional[str] = None,
        all_vectors: Optional[bool] = None,
    ) -> List[float]:
        query_params: Dict[str, Any] = dict(
            object_ids=object_ids,
            collection_name=collection_name,
        )
        if named_vector is not None:
            query_params["named_vector"] = named_vector
        if all_vectors is not None:
            query_params["all_vectors"] = all_vectors

        return self.config.get_objects_vectors.get(
            query_params=query_params, logger=self.logger
        )

    def add_object_references(
        self,
        add_object_references_request: VectorAddObjectReferencesRequest,
    ) -> None:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.add_object_references.post_json(
            add_object_references_request.model_dump(mode="json"),
            logger=self.logger,
        )

    def delete_object(
        self,
        object_id: str,
        collection_name: str,
        delete_all_object_references: Optional[bool] = None,
        reference_collection_name: Optional[str] = None,
        reference_property_name: Optional[str] = None,
    ) -> List[float]:
        query_params: Dict[str, Any] = dict(
            object_id=object_id,
            collection_name=collection_name,
        )
        if delete_all_object_references is not None:
            query_params["delete_all_object_references"] = delete_all_object_references
        if reference_collection_name is not None:
            query_params["reference_collection_name"] = reference_collection_name
        if reference_property_name is not None:
            query_params["reference_property_name"] = reference_property_name

        return self.config.delete_object.delete(
            query_params=query_params, logger=self.logger
        )
