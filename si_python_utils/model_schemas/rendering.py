from typing import Any, Dict, List, Optional, Union

from pydantic import Field

from .common import StrictBaseModel
from .files import UploadFiles
from .images import ImageFiles
from .spatial import BoundingBox, ThreeDimensional


class RenderingDetails(StrictBaseModel):
    num_renders: Optional[int] = None
    only_northern_hemisphere: Optional[bool] = None
    fast_mode: Optional[bool] = None
    render_alpha_maps: Optional[bool] = None
    render_depth_maps: Optional[bool] = None
    render_disparity_maps: Optional[bool] = None


class RenderAssetRequest(StrictBaseModel):
    uid: Optional[str] = None
    rendering_details: RenderingDetails
    asset_files: UploadFiles


class MissingTextures(StrictBaseModel):
    count: Optional[int] = 0
    file_path_to_color: Optional[Dict[str, Any]] = Field(default_factory=dict)  # TBD
    files: Optional[List[str]] = Field(default_factory=list)


class RenderingSceneSize(StrictBaseModel):
    bbox_max: List[float]
    bbox_min: List[float]


class AssetMetadata(StrictBaseModel):
    animation_count: int
    armature_count: int
    edge_count: int
    file_size: int
    lamp_count: int
    linked_files: List[str]
    material_count: int
    mesh_count: int
    missing_textures: MissingTextures
    object_count: int
    poly_count: int
    random_color: Optional[Union[str, int, float, None]] = None
    scene_size: RenderingSceneSize
    shape_key_count: int
    vert_count: int

    @property
    def bounding_box(self) -> BoundingBox:
        return BoundingBox(
            min=ThreeDimensional(
                X=self.scene_size.bbox_min[0],
                Y=self.scene_size.bbox_min[1],
                Z=self.scene_size.bbox_min[2],
            ),
            max=ThreeDimensional(
                X=self.scene_size.bbox_max[0],
                Y=self.scene_size.bbox_max[1],
                Z=self.scene_size.bbox_max[2],
            ),
        )


class RenderAssetResponse(StrictBaseModel):
    uid: Optional[str] = None
    rendering_details: RenderingDetails
    image_files: ImageFiles
    asset_metadata: AssetMetadata
