from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import Field

from si_python_utils.helpers.mongo import MongoUpdateOperator

from .common import StrictBaseModel
from .rendering import AssetMetadata
from .spatial import ThreeDimensional


class DocumentMetadata(StrictBaseModel):
    file_stem: Optional[str] = None
    mime_type: Optional[str] = None
    has_embedding: bool = False
    # embedding_details: Optional[str] = None
    asset_metadata: Optional[AssetMetadata] = None
    size: Optional[ThreeDimensional] = None

    @property
    def filename(self) -> str:
        return f"{self.file_stem}.{self.mime_type.lstrip('.')}"


class DocumentData(StrictBaseModel):
    main_url: Optional[str] = None
    preview_urls: List[str] = Field(default_factory=list)

    def get_main_url_str(self) -> str:
        return str(self.main_url or "")

    def get_preview_url_strs(self) -> List[str]:
        return [str(u) for u in self.preview_urls]


class Document(StrictBaseModel):
    uid: str
    document_data: DocumentData
    metadata: DocumentMetadata
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    updated_at: Optional[str] = None


class DocumentUpload(StrictBaseModel):
    # destination: Documentestination
    document: Document


class DocumentUpdatePayload(StrictBaseModel):
    filter_criteria: Dict[str, Any]
    update_data: Dict[MongoUpdateOperator, Dict[str, Any]]


class DocumentUpdate(StrictBaseModel):
    # destination: Documentestination
    uid: Optional[str] = None
    payload: DocumentUpdatePayload
