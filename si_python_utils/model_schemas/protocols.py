from typing import Protocol

from pydantic import HttpUrl


class HasUid(Protocol):
    uid: str


class HasUrlString(Protocol):
    url: str


class HasUrlLink(Protocol):
    url: HttpUrl
