from pathlib import Path
from typing import List, Optional, Union

from pydantic import HttpUrl

from .common import Base64StringContent, StrictBaseModel


class RelativeFilePathAndParentFolder(StrictBaseModel):
    relative_file_path: str
    parent_folder: str

    def insert_subfolder_into_path(self, new_folder: Union[str, Path]) -> Path:
        """
        Inserts `new_folder` as a subdirectory directly under `parent_folder`
        and appends the relative path underneath it.

        Returns:
            Path: A new path of the form `parent_folder / new_folder / relative_path`
        """
        parent: Path = Path(self.parent_folder)
        rel_path: Path = Path(self.relative_file_path)

        try:
            rel_to_parent: Path = rel_path.relative_to(parent)
        except ValueError as e:
            raise ValueError(
                f"`relative_file_path` must be a subpath of `parent_folder`."
                f"Got: {rel_path=} not under {parent=}"
            ) from e

        return parent / new_folder / rel_to_parent


class FileDetails(StrictBaseModel):
    file_stem: str
    mime_type: str
    parent: Optional[str] = None

    @property
    def filename(self) -> str:
        return f"{self.file_stem}.{self.mime_type.lstrip('.')}"

    @property
    def as_path(self) -> Path:
        return (
            Path(self.filename)
            if not self.parent
            else Path(self.parent) / self.filename
        )


class FileUpload(StrictBaseModel):
    file_details: FileDetails
    file_content: Base64StringContent

    def __str__(self):
        truncated_content: Optional[str]
        content_length: int
        if self.file_content.base64_string_content is not None:
            truncated_content = self.file_content.base64_string_content[:16] + "..."
            content_length = len(self.file_content.base64_string_content)
        else:
            truncated_content = None
            content_length = 0

        return (
            f"{FileUpload.__name__}("
            f"file_stem={self.file_details.file_stem}, "
            f"mime_type={self.file_details.mime_type}, "
            f"base64_string_content={truncated_content} (length={content_length}), "
        )

    def __repr__(self) -> str:
        return self.__str__()


class UploadFile(StrictBaseModel):
    file_upload: FileUpload
    uid: Optional[str] = None
    url: Union[str, HttpUrl]

    def get_url_str(self) -> str:
        return str(self.url) if isinstance(self.url, HttpUrl) else self.url


class UploadFiles(StrictBaseModel):
    upload_files: List[UploadFile]

    def get_urls(self) -> List[str]:
        return [file.get_url_str() for file in self.upload_files]

    def get_uids(self) -> List[str]:
        return [file.uid for file in self.upload_files]

    def get_filenames(self) -> List[str]:
        return [file.file_upload.get_file_name() for file in self.upload_files]
