from logging import Logger, getLogger
from typing import Any, Dict, List, Optional, Union

from si_python_utils.configs.mongo_config import (
    LibraryServiceConfig,
    get_library_service_config,
)
from si_python_utils.helpers.mongo import MongoComparisonOperator
from si_python_utils.model_schemas.library import (
    Document,
    DocumentUpdate,
    DocumentUpload,
)


class LibraryServiceClient:
    def __init__(
        self,
        config: Optional[LibraryServiceConfig] = None,
        logger: Optional[Logger] = None,
    ):
        self.config = config or get_library_service_config()
        self.logger = logger or getLogger(__name__)

    def upload_document(
        self,
        database_name: str,
        collection_name: str,
        document_upload: DocumentUpload,
    ) -> str:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.upload_document.post_json(
            document_upload.model_dump(mode="json"),
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            logger=self.logger,
        )

    def update_document(
        self,
        database_name: str,
        collection_name: str,
        document_update: DocumentUpdate,
    ) -> Optional[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.update_document.post_json(
            document_update.model_dump(mode="json"),
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            logger=self.logger,
        )

    def update_documents(
        self,
        database_name: str,
        collection_name: str,
        documents_update: DocumentUpdate,
    ) -> Optional[str]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        return self.config.update_documents.post_json(
            documents_update.model_dump(mode="json"),
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            logger=self.logger,
        )

    def download_document_by_uid(
        self,
        uid: str,
        database_name: str,
        collection_name: str,
        uid_name: str = "uid",
        is_library_id: bool = False,
    ) -> Document:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Any] = dict(
            uid_name=uid_name,
            is_library_id=is_library_id,
        )

        _document: Any = self.config.download_document_by_uid.get(
            uid=uid,  # key word path param
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            query_params=query_params,
            logger=self.logger,
        )

        document: Document = Document(**_document)

        return document

    def download_documents_by_filter(
        self,
        database_name: str,
        collection_name: str,
        filter_key: Optional[str] = None,
        filter_values: Optional[Union[str, List[str]]] = None,
        filter_operator: Optional[MongoComparisonOperator] = None,
    ) -> List[Document]:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Any] = dict()
        if filter_key:
            query_params["filter_key"] = filter_key
        if filter_values:
            query_params["filter_values"] = filter_values
        if filter_operator:
            query_params["filter_operator"] = filter_operator

        _documents: List[Any] = self.config.download_documents_by_filter.get(
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            query_params=query_params,
            logger=self.logger,
        )

        documents: List[Document] = [Document(**_document) for _document in _documents]

        return documents

    def download_single_document_collection_document(
        self,
        database_name: str,
        collection_name: str,
    ) -> Document:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        _document: Any = self.config.download_document_by_uid.get(
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            logger=self.logger,
        )

        document: Document = Document(**_document)

        return document

    def delete_document_by_uid(
        self,
        database_name: str,
        collection_name: str,
        uid: str,
        uid_name: str = "uid",
        is_library_id: bool = False,
    ) -> None:
        """
        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        query_params: Dict[str, Any] = dict(is_library_id=is_library_id)

        return self.config.delete_document_by_uid.delete(
            database_name=database_name,  # key word path param
            collection_name=collection_name,  # key word path param
            uid_name=uid_name,  # key word path param
            uid=uid,  # key word path param
            query_params=query_params,
            logger=self.logger,
        )
