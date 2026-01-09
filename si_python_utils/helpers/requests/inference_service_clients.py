from logging import Logger, getLogger
from typing import Any, List, Optional

from si_python_utils.configs.inference_config import (
    BLIPInferenceServiceConfig,
    CLIPInferenceServiceConfig,
    METAPEInferenceServiceConfig,
    get_blip_inference_service_config,
    get_clip_inference_service_config,
    get_meta_pe_inference_service_config,
)
from si_python_utils.model_schemas.images import ImageFile


class BLIPServiceClient:
    def __init__(
        self,
        config: Optional[BLIPInferenceServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_blip_inference_service_config()
        self.logger = logger or getLogger(__name__)

    def embed_images(self, images: List[ImageFile]) -> List[List[float]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_images.post_json(
            json_payload=[image.model_dump(mode="json") for image in images],
            logger=self.logger,
        )

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_text.post_json(texts, logger=self.logger)

    def caption_images(self, images: List[Any]) -> List[str]:
        return self.config.caption_images.post_json(
            {"images": images}, logger=self.logger
        )

    def tag_images(self, images: List[Any]) -> List[str]:
        return self.config.tag_images.post_json({"images": images}, logger=self.logger)


class CLIPServiceClient:
    def __init__(
        self,
        config: Optional[CLIPInferenceServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_clip_inference_service_config()
        self.logger = logger or getLogger(__name__)

    def embed_images(self, images: List[ImageFile]) -> List[List[float]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_images.post_json(
            [image.model_dump(mode="json") for image in images],
            logger=self.logger,
        )

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_text.post_json({"texts": texts}, logger=self.logger)


class METAPEServiceClient:
    def __init__(
        self,
        config: Optional[METAPEInferenceServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_meta_pe_inference_service_config()
        self.logger = logger or getLogger(__name__)

    def embed_images(self, images: List[ImageFile]) -> List[List[float]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_images.post_json(
            [image.model_dump(mode="json") for image in images],
            logger=self.logger,
        )

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.embed_text.post_json(texts, logger=self.logger)
