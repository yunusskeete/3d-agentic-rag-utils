import base64


def get_substring_between(s: str, start: str = "", end: str = "") -> str:
    """
    Returns the substring between two substrings.

    Parameters:
        s (str): The string to search within.
        start (str): The starting substring. If not provided, starts from the beginning of the string.
        end (str): The ending substring. If not provided, goes until the end of the string.

    Returns:
        str: The substring between the start and end substrings, or an empty string if not found.
    """
    start_idx = 0
    end_idx = len(s)

    if start:
        start_idx = s.find(start)
        if start_idx == -1:
            return ""  # Start substring not found
        start_idx += len(start)

    if end:
        end_idx = s.find(end, start_idx)
        if end_idx == -1:
            return ""  # End substring not found

    return s[start_idx:end_idx]


def str_to_bool(s: str) -> bool:
    """
    Convert a string to a boolean value.

    This function takes a string `s` and converts it to a boolean value. The conversion is case-insensitive.
    The following values are considered `True`: "true", "1", "t", "y", "yes".

    Parameters:
        s (str): The string to be converted to a boolean.

    Returns:
        bool: The boolean value corresponding to the input string.

    Example:
        >>> str_to_bool("True")
        True
        >>> str_to_bool("1")
        True
        >>> str_to_bool("t")
        True
        >>> str_to_bool("y")
        True
        >>> str_to_bool("yes")
        True
        >>> str_to_bool("false")
        False
        >>> str_to_bool("0")
        False
        >>> str_to_bool("f")
        False
        >>> str_to_bool("n")
        False
        >>> str_to_bool("no")
        False
    """
    return s.lower() in ["true", "1", "t", "y", "yes"]


def encode_to_base64(text: str) -> str:
    """
    Encode a text string into base64.

    Args:
        text (str): The input text.

    Returns:
        str: Base64-encoded version of the input.
    """
    encoded_bytes = base64.b64encode(text.encode("utf-8"))

    return encoded_bytes.decode("utf-8")
