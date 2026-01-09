from typing import List, Optional

from .common import StrictBaseModel, UidWithUrl
from .files import FileDetails, FileUpload


class StorageUrlUpdateItem(UidWithUrl):
    pass


class S3ObjectReference(StrictBaseModel):
    bucket_name: str
    region: str
    key: str

    @property
    def object_url(self) -> str:
        return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{self.key}"


class S3ObjectLocation(StrictBaseModel):
    bucket_name: str
    prefix: str
    region: Optional[str] = None


class S3FileUpload(StrictBaseModel):
    destinaton: S3ObjectLocation
    payload: FileUpload


class S3FolderUpload(StrictBaseModel):
    destination: S3ObjectLocation
    payloads: List[FileUpload]


class S3FileDeletion(StrictBaseModel):
    destination: S3ObjectLocation
    file_details: FileDetails

    @property
    def file_key(self) -> str:
        return (
            f"{self.destination.prefix}"
            f"/{self.file_details.file_stem}"
            f".{self.file_details.mime_type}"
        )


class S3FolderDeletion(StrictBaseModel):
    destination: S3ObjectLocation


class S3UploadResponse(StrictBaseModel):
    console_url: str
    object_url: str
