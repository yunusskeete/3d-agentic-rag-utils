from typing import Any, Dict, List, Optional

from pydantic import Field

from .common import StrictBaseModel
from .images import ImageFiles
from .spatial import ThreeDimensional


class MetadataQuery(StrictBaseModel):
    creation_time: bool = False
    last_update_time: bool = False
    distance: bool = False
    certainty: bool = False
    score: bool = False
    explain_score: bool = False
    is_consistent: bool = False
    # rerank_score: Optional[float] = None


class VectorCollectionAndEmbeddingDetails(StrictBaseModel):
    collection_name: str
    embedding_provider: str
    named_vector: Optional[str] = None


class VectorInsertObjectRequest(StrictBaseModel):
    uid: str
    collection_name: str
    object_properties: Dict[str, Any]


class VectorAddObjectReferencesRequest(StrictBaseModel):
    uid: str
    collection_name: str
    reference_property_name: str
    reference_uids: List[str]


class VectorEmbedImagesRequest(StrictBaseModel):
    uid: Optional[str] = None
    embedding_details: VectorCollectionAndEmbeddingDetails
    image_files: ImageFiles
    object_properties: Optional[Dict[str, Any]] = None


class NearTextsRequest(StrictBaseModel):
    embedding_details: VectorCollectionAndEmbeddingDetails
    descriptions: List[str]
    num_items_returned: int
    metadata_query: Optional[MetadataQuery] = Field(default_factory=MetadataQuery)


class NearImagesRequest(StrictBaseModel):
    embedding_details: VectorCollectionAndEmbeddingDetails
    image_files: ImageFiles
    num_items_returned: int
    metadata_query: Optional[MetadataQuery] = Field(default_factory=MetadataQuery)


class NearVectorRequest(StrictBaseModel):
    embedding_details: VectorCollectionAndEmbeddingDetails
    query_vector: List[float]
    num_items_returned: int
    include_vector: bool = False
    # return_metadata: bool = False
    metadata_query: Optional[MetadataQuery] = Field(default_factory=MetadataQuery)


class WeaviteCollectionProperties(StrictBaseModel):
    description: str
    dataset_uid: str


class AssetVectorProperties(StrictBaseModel):
    size: ThreeDimensional
