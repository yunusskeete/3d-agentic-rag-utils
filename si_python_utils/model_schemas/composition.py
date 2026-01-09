from typing import Optional

from .common import StrictBaseModel
from .spatial import SceneSize


class SceneCompositionRequest(StrictBaseModel):
    description: str
    style_prompt: Optional[str] = None
    scene_size: SceneSize
