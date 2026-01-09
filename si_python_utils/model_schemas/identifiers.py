from typing import Optional

from .base64_helpers import Base64Decodable
from .common import StrictBaseModel


class UidWithStringContent(StrictBaseModel):
    uid: str
    string_content: str


class UidWithBase64StringContent(StrictBaseModel, Base64Decodable):
    uid: str
    base64_string_content: str


class UidWithOptionalBase64StringContent(StrictBaseModel, Base64Decodable):
    uid: str
    base64_string_content: Optional[str] = None
