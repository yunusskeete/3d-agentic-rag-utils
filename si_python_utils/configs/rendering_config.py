import os
from typing import Literal, Optional

from si_python_utils.model_schemas.common import StrictBaseModel
from si_python_utils.model_schemas.rendering import RenderingDetails
from si_python_utils.model_schemas.request import (
    EndpointConfig,
    ServiceConnectionDetails,
    get_service_connection_details,
)


class BPYConfig(StrictBaseModel):
    depth_maps: Optional[bool] = False
    disparity_maps: Optional[bool] = False
    render_alpha: Optional[bool] = False
    engine: Optional[Literal["CYCLES", "BLENDER_EEVEE"]] = "CYCLES"
    only_northern_hemisphere: Optional[bool] = False
    num_renders: Optional[int] = 12
    render_file_format: Optional[
        Literal[
            "BMP",
            "IRIS",
            "PNG",
            "JPEG",
            "JPEG2000",
            "TARGA",
            "TARGA_RAW",
            "CINEON",
            "DPX",
            "OPEN_EXR_MULTILAYER",
            "OPEN_EXR",
            "HDR",
            "TIFF",
            "AVI_JPEG",
            "AVI_RAW",
            "FRAMESERVER",
            "H264",
            "FFMPEG",
            "THEORA",
            "XVID",
        ]
    ] = "PNG"
    render_colour_mode: Optional[
        Literal[
            "BW",
            "RGB",
            "RGBA",
        ]
    ] = "RGBA"
    resolution_x: Optional[int] = 512
    resolution_y: Optional[int] = 512
    resolution_percentage: Optional[int] = 100
    device: Optional[Literal["CPU", "CPU"]] = "CPU"
    samples: Optional[int] = 20
    diffuse_bounces: Optional[int] = 1
    glossy_bounces: Optional[int] = 1
    transparent_max_bounces: Optional[int] = 3
    transmission_bounces: Optional[int] = 3
    filter_width: Optional[float] = 0.01
    use_denoising: Optional[bool] = True
    film_transparent: Optional[bool] = True
    compute_device_type: Optional[Literal["CUDA", "OPENCL", "OPTIX", "NONE"]] = "NONE"
    fast_mode: Optional[bool] = False


class RenderingServiceConfig(StrictBaseModel):
    render_asset: EndpointConfig


class RenderingDetailsConfig(RenderingDetails):
    pass


def get_bpy_config() -> BPYConfig:
    return BPYConfig(
        depth_maps=os.environ.get("RENDER_DEPTH_MAPS", "false").lower() == "true",
        disparity_maps=os.environ.get("RENDER_DISPARITY_MAPS", "false").lower()
        == "true",
        render_alpha=os.environ.get("RENDER_ALPHA", "false").lower() == "true",
        engine=os.environ.get("ENGINE").upper() or None,
        only_northern_hemisphere=(
            os.environ.get("ONLY_NORTHERN_HEMISPHERE", "false").lower() == "true"
        ),
        num_renders=int(os.environ.get("NUM_RENDERS", 12)),
        render_file_format=os.environ.get("RENDER_FILE_FORMAT").upper() or None,
        render_colour_mode=os.environ.get("RENDER_COLOUR_MODE").upper() or None,
        resolution_x=int(os.environ.get("RESOLUTION_X", 512)),
        resolution_y=int(os.environ.get("RESOLUTION_Y", 512)),
        resolution_percentage=int(os.environ.get("RESOLUTION_PERCENTAGE", 100)),
        device=os.environ.get("DEVICE").upper() or None,
        samples=int(os.environ.get("SAMPLES", 20)),
        diffuse_bounces=int(os.environ.get("DIFFUSE_BOUNCES", 1)),
        glossy_bounces=int(os.environ.get("GLOSSY_BOUNCES", 1)),
        transparent_max_bounces=int(os.environ.get("TRANSPARENT_MAX_BOUNCES", 3)),
        transmission_bounces=int(os.environ.get("TRANSMISSION_BOUNCES", 3)),
        filter_width=float(os.environ.get("FILTER_WIDTH", 0.01)),
        use_denoising=os.environ.get("USE_DENOISING", "false").lower() == "true",
        film_transparent=os.environ.get("FILM_TRANSPARENT", "false").lower() == "true",
        compute_device_type=os.environ.get("COMPUTE_DEVICE_TYPE").upper() or None,
        fast_mode=os.environ.get("FAST_MODE", "false").lower() == "true",
    )


def get_rendering_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> RenderingServiceConfig:
    prefix: str = "RENDERING"

    conn: ServiceConnectionDetails = conn or get_service_connection_details(prefix)

    return RenderingServiceConfig(
        render_asset=EndpointConfig(
            connection=conn,
            endpoint="/render/asset",
        )
    )


def get_rendering_details_config() -> RenderingDetailsConfig:
    return RenderingDetailsConfig(
        num_renders=int(os.environ.get("NUM_RENDERS", 12)),
        only_northern_hemisphere=(
            os.environ.get("ONLY_NORTHERN_HEMISPHERE", "false").lower() == "true"
        ),
        render_alpha_maps=os.environ.get("RENDER_ALPHA", "false").lower() == "true",
        render_depth_maps=(
            os.environ.get("RENDER_DEPTH_MAPS", "false").lower() == "true"
        ),
        render_disparity_maps=(
            os.environ.get("RENDER_DISPARITY_MAPS", "false").lower() == "true"
        ),
    )
