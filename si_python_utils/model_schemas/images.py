from typing import List, Optional, Union

from pydantic import HttpUrl

from .common import StrictBaseModel
from .files import FileUpload


class ImageFile(StrictBaseModel):
    file_upload: FileUpload
    uid: Optional[str] = None
    url: Optional[Union[str, HttpUrl]] = None

    def get_url_str(self) -> str:
        return str(self.url) if isinstance(self.url, HttpUrl) else self.url


class ImageFiles(StrictBaseModel):
    images: List[ImageFile]

    def get_urls(self) -> List[str]:
        return [image.get_url_str() for image in self.images]

    def get_uids(self) -> List[str]:
        return [image.uid for image in self.images]

    def get_filenames(self) -> List[str]:
        return [image.file_upload.get_file_name() for image in self.images]
