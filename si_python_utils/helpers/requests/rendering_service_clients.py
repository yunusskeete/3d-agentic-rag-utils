from logging import Logger, getLogger
from typing import Any, Optional

from si_python_utils.configs.rendering_config import (
    RenderingServiceConfig,
    get_rendering_service_config,
)
from si_python_utils.model_schemas.rendering import (
    RenderAssetRequest,
    RenderAssetResponse,
)


class RenderingServiceClient:
    def __init__(
        self,
        config: Optional[RenderingServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_rendering_service_config()
        self.logger = logger or getLogger(__name__)

    def render_asset(
        self, render_asset_request: RenderAssetRequest
    ) -> RenderAssetResponse:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        _render_asset_response: Any = self.config.render_asset.post_json(
            render_asset_request.model_dump(mode="json"), logger=self.logger
        )

        render_asset_response = RenderAssetResponse(**_render_asset_response)

        return render_asset_response
