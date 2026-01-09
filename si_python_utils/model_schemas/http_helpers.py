from typing import Optional, Union

from pydantic import BaseModel, HttpUrl


class UrlAccessor(BaseModel):
    """
    Mixin to provide normalized access to a URL field
    that can be a HttpUrl, string, or None.
    """

    url: Optional[Union[HttpUrl, str]] = None

    def get_url_str(self) -> str:
        """
        Returns a string representation of the URL, or an empty string if None.
        """
        if self.url is None:
            return ""

        return str(self.url)

    def get_url_link(self) -> str:
        """
        Returns the URL as an HttpUrl if valid, otherwise None.
        """
        if isinstance(self.url, HttpUrl):
            return self.url

        try:
            return HttpUrl(self.url) if self.url is not None else None
        except Exception:  # pylint: disable=broad-exception-caught
            return None
