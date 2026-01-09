import os
from typing import Any, Dict, Optional

from pydantic import BaseModel, model_validator

from si_python_utils.model_schemas.common import StrictBaseModel
from si_python_utils.model_schemas.request import (
    EndpointConfig,
    ServiceConnectionDetails,
    get_service_connection_details,
)


class WeaviateProtocolParams(StrictBaseModel):
    host: str
    port: int
    secure: bool


class WeaviateConnectionParams(StrictBaseModel):
    http: WeaviateProtocolParams
    grpc: WeaviateProtocolParams


class WeaviateTimeout(StrictBaseModel):
    init: int
    query: int
    insert: int


class WeaviateConfig(BaseModel):
    timeout: WeaviateTimeout
    connection_params: WeaviateConnectionParams
    use_weaviate_cloud_service: bool
    wcs_cluster_url: Optional[str] = None
    wcs_api_key: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def check_cloud_service_setup_params_present(cls, values) -> Dict[str, Any]:
        if values.get("use_weaviate_cloud_service"):
            if not values.get("wcs_cluster_url"):
                raise ValueError(
                    "Weaviate cloud service cluster url must be specified if `use_weaviate_cloud_service` is True."
                )

            if not values.get("wcs_api_key"):
                raise ValueError(
                    "Weaviate cloud service api key must be specified if `use_weaviate_cloud_service` is True."
                )

        return values


class VectorServiceConfig(StrictBaseModel):
    embed_images: EndpointConfig
    embed_images_individually: EndpointConfig
    near_text: EndpointConfig
    near_texts: EndpointConfig
    near_images: EndpointConfig
    near_vector: EndpointConfig
    insert_object: EndpointConfig
    get_object: EndpointConfig
    get_objects: EndpointConfig
    get_object_vector: EndpointConfig
    get_objects_vectors: EndpointConfig
    add_object_references: EndpointConfig
    delete_object: EndpointConfig


class VectorConfig(StrictBaseModel):
    collection_name: str
    embedding_provider: str
    named_vector: Optional[str]


def get_weaviate_connection_params() -> WeaviateConnectionParams:
    return WeaviateConnectionParams(
        http=WeaviateProtocolParams(
            host=os.environ.get("WEAVIATE_HTTP_HOST", "localhost"),
            port=int(os.environ.get("WEAVIATE_HTTP_PORT", 8080)),
            secure=os.environ.get("WEAVIATE_HTTP_SECURE", "false").lower() == "true",
        ),
        grpc=WeaviateProtocolParams(
            host=os.environ.get("WEAVIATE_GRPC_HOST", "localhost"),
            port=int(os.environ.get("WEAVIATE_GRPC_PORT", 50051)),
            secure=os.environ.get("WEAVIATE_GRPC_SECURE", "false").lower() == "true",
        ),
    )


def get_weavaite_timeout() -> WeaviateTimeout:
    return WeaviateTimeout(
        init=int(os.environ.get("WEAVIATE_INITIALISATION_TIMEOUT")),
        query=int(os.environ.get("WEAVIATE_QUERY_TIMEOUT")),
        insert=int(os.environ.get("WEAVIATE_INSERT_TIMEOUT")),
    )


def get_weaviate_config() -> WeaviateConfig:
    return WeaviateConfig(
        timeout=get_weavaite_timeout(),
        connection_params=get_weaviate_connection_params(),
        use_weaviate_cloud_service=os.environ.get(
            "USE_WEAVIATE_CLOUD_SERVICE", "false"
        ).lower()
        == "true",
        wcs_cluster_url=os.environ.get("WCS_REST_ENDPOINT"),
        wcs_api_key=os.environ.get("WCS_ADMIN_KEY"),
    )


def get_vector_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> VectorServiceConfig:
    conn: ServiceConnectionDetails = conn or get_service_connection_details("VECTOR")

    return VectorServiceConfig(
        embed_images=EndpointConfig(connection=conn, endpoint="/embed/images"),
        embed_images_individually=EndpointConfig(
            connection=conn, endpoint="/embed/images/individually"
        ),
        near_text=EndpointConfig(connection=conn, endpoint="/near/text"),
        near_texts=EndpointConfig(connection=conn, endpoint="/near/texts"),
        near_images=EndpointConfig(connection=conn, endpoint="/near/images"),
        near_vector=EndpointConfig(connection=conn, endpoint="/near/vector"),
        insert_object=EndpointConfig(connection=conn, endpoint="/object/insert"),
        get_object=EndpointConfig(connection=conn, endpoint="/object/object"),
        get_objects=EndpointConfig(connection=conn, endpoint="/object/objects"),
        get_object_vector=EndpointConfig(connection=conn, endpoint="/object/vector"),
        get_objects_vectors=EndpointConfig(
            connection=conn, endpoint="/object/s/vector"
        ),
        add_object_references=EndpointConfig(
            connection=conn, endpoint="/object/references/add"
        ),
        delete_object=EndpointConfig(connection=conn, endpoint="/object/delete"),
    )


def get_vector_config() -> VectorConfig:
    return VectorConfig(
        collection_name=os.environ.get("WEAVIATE_COLLECTION_NAME"),
        embedding_provider=os.environ.get("WEAVIATE_EMBEDDING_PROVIDER"),
        named_vector=os.environ.get("WEAVIATE_NAMED_VECTOR"),
    )
