from pydantic import BaseModel, ConfigDict

from .base64_helpers import Base64Decodable
from .http_helpers import UrlAccessor


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Uid(StrictBaseModel):
    uid: str


class StringContent(StrictBaseModel):
    string: str


class Base64StringContent(StrictBaseModel, Base64Decodable):
    base64_string_content: str


class UrlString(StrictBaseModel, UrlAccessor):
    # url: str
    pass


class UrlLink(StrictBaseModel, UrlAccessor):
    # url: HttpUrl
    pass


class UidWithUrl(StrictBaseModel, UrlAccessor):
    uid: str
    # url: Union[str, HttpUrl]
    pass
