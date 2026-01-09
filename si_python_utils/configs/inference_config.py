from typing import Optional

from si_python_utils.model_schemas.common import StrictBaseModel
from si_python_utils.model_schemas.request import (
    EndpointConfig,
    ServiceConnectionDetails,
    get_service_connection_details,
)


class BLIPInferenceServiceConfig(StrictBaseModel):
    embed_images: EndpointConfig
    embed_text: EndpointConfig
    caption_images: EndpointConfig
    tag_images: EndpointConfig


class CLIPInferenceServiceConfig(StrictBaseModel):
    embed_images: EndpointConfig
    embed_text: EndpointConfig


class METAPEInferenceServiceConfig(StrictBaseModel):
    embed_images: EndpointConfig
    embed_text: EndpointConfig


def get_blip_inference_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> BLIPInferenceServiceConfig:
    conn: ServiceConnectionDetails = conn or get_service_connection_details(
        "BLIP_INFERENCE"
    )

    return BLIPInferenceServiceConfig(
        embed_images=EndpointConfig(connection=conn, endpoint="/features/images"),
        embed_text=EndpointConfig(connection=conn, endpoint="/features/text"),
        caption_images=EndpointConfig(connection=conn, endpoint="/caption/images"),
        tag_images=EndpointConfig(connection=conn, endpoint="/tag/images"),
    )


def get_clip_inference_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> CLIPInferenceServiceConfig:
    conn: ServiceConnectionDetails = conn or get_service_connection_details(
        "CLIP_INFERENCE"
    )

    return CLIPInferenceServiceConfig(
        embed_images=EndpointConfig(connection=conn, endpoint="/features/images"),
        embed_text=EndpointConfig(connection=conn, endpoint="/features/text"),
    )


def get_meta_pe_inference_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> METAPEInferenceServiceConfig:
    conn: ServiceConnectionDetails = conn or get_service_connection_details(
        "META_PE_INFERENCE"
    )

    return METAPEInferenceServiceConfig(
        embed_images=EndpointConfig(connection=conn, endpoint="/features/images"),
        embed_text=EndpointConfig(connection=conn, endpoint="/features/text"),
    )
