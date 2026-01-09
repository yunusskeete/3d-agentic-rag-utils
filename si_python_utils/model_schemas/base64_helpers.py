import base64


class Base64Decodable:
    base64_string_content: str

    def get_content_bytes(self) -> bytes:
        return (
            base64.b64decode(self.base64_string_content)
            if self.base64_string_content
            else b""
        )

    def get_content_str(self) -> str:
        return self.base64_string_content or ""
