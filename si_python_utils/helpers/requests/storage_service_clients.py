from logging import Logger, getLogger
from typing import Any, Dict, List, Optional, Union

from fastapi.responses import FileResponse

from si_python_utils.configs.s3_config import (
    StorageServiceConfig,
    get_storage_service_config,
)
from si_python_utils.model_schemas.common import UrlLink
from si_python_utils.model_schemas.storage import (
    S3FileUpload,
    S3FolderUpload,
    S3UploadResponse,
)


class StorageServiceClient:
    def __init__(
        self,
        config: Optional[StorageServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_storage_service_config()
        self.logger = logger or getLogger(__name__)

    def upload_file(self, file_upload: S3FileUpload) -> S3UploadResponse:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        _s3_upload_response: Any = self.config.upload_file.post_json(
            file_upload.model_dump(mode="json"), logger=self.logger
        )

        s3_upload_response = S3UploadResponse(**_s3_upload_response)

        return s3_upload_response

    def upload_folder(self, folder_upload: S3FolderUpload) -> S3UploadResponse:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        _s3_upload_response: Any = self.config.upload_folder.post_json(
            folder_upload.model_dump(mode="json"), logger=self.logger
        )

        s3_upload_response = S3UploadResponse(**_s3_upload_response)

        return s3_upload_response

    def download_file(
        self,
        file_request: UrlLink,
        stream: Optional[bool] = None,
        is_console_url: Optional[bool] = None,
    ) -> FileResponse:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Union[str, bool]] = dict()

        if stream is not None:
            query_params["stream"] = stream
        if is_console_url is not None:
            query_params["is_console_url"] = is_console_url

        return self.config.download_file.post_json(
            file_request.model_dump(mode="json"),
            query_params=query_params,
            logger=self.logger,
            return_json=False,
        )

    def download_folder(self, folder_request: UrlLink) -> FileResponse:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.download_folder.post_json(
            folder_request.model_dump(mode="json"),
            logger=self.logger,
            return_json=False,
        )

    def get_s3_object_details(
        self, prefix: Optional[str] = None, max_calls: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Union[str, int]] = dict()

        if prefix is not None:
            query_params["prefix"] = prefix
        if max_calls is not None:
            query_params["max_calls"] = max_calls

        return self.config.get_s3_objects_details.get(
            query_params=query_params, logger=self.logger
        )

    def delete_file(
        self,
        prefix: Optional[str] = None,
        file_stem: Optional[str] = None,
        file_type: Optional[str] = None,
    ) -> None:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Union[str, int]] = dict()

        if prefix is not None:
            query_params["prefix"] = prefix
        if file_stem is not None:
            query_params["file_stem"] = file_stem
        if file_type is not None:
            query_params["file_type"] = file_type

        return self.config.delete_file.delete(
            query_params=query_params, logger=self.logger
        )

    def delete_folder(self, prefix: Optional[str] = None) -> None:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Union[str, int]] = dict()

        if prefix is not None:
            query_params["prefix"] = prefix

        return self.config.delete_folder.delete(
            query_params=query_params, logger=self.logger
        )
