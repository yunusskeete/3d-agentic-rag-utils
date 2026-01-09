import os
from typing import Dict, List
from urllib.parse import ParseResult, parse_qs, quote, unquote, urlparse

from si_python_utils.model_schemas.storage import S3ObjectReference


def construct_s3_object_url(
    bucket_name: str, region: str, object_key: str, is_folder: bool
) -> str:
    """
    Construct a virtual-hosted style S3 object URL.

    Parameters:
        bucket_name (str): The name of the S3 bucket.
        region (str): The AWS region of the S3 bucket.
        object_key (str): The S3 object key.
        is_folder (bool): Whether the object is a folder or not.

    Returns:
        str: The constructed S3 URL.

    Example:
        >>> construct_s3_object_url(
        ...     "my-bucket", "eu-north-1", "my-object", False
        ... )
        'https://my-bucket.s3.eu-north-1.amazonaws.com/my-object'
    """
    key_path: str = (object_key + "/") if is_folder else object_key

    return f"https://{bucket_name}.s3.{region}.amazonaws.com/{key_path}"


def parse_s3_console_url(url: str) -> S3ObjectReference:
    """
    Parses an S3 console URL and returns the bucket name, region, and object key.

    Parameters:
        url (str): The S3 console URL to be parsed.

    Returns:
        S3ObjectReference: A class containing the bucket name, region, and object key.

    Example:
        >>> parse_s3_console_url(
        ...     "https://us-west-2.console.aws.amazon.com/s3/buckets/my-bucket?region=us-west-2&bucketType=general&prefix=my-object%2F&showversions=false"
        ... )
        ('my-bucket', 'us-west-2', 'my-object')
    """

    parsed_url: ParseResult = urlparse(url)
    query_params: Dict[str, List[str]] = parse_qs(parsed_url.query)

    bucket_name: str = parsed_url.path.split("/")[-1]
    region: str = query_params.get("region", [""])[0]
    prefix: str = query_params.get("prefix", [""])[0]

    object_key: str = (
        unquote(  # Replace %xx escapes by their single-character equivalent - e.g. unquote('abc%20def') -> 'abc def'
            prefix.rstrip("/")  # Remove the trailing slash from the prefix
        )
    )

    return S3ObjectReference(bucket_name=bucket_name, region=region, key=object_key)


def map_object_url_to_console_url(
    url: str,
    is_folder: bool,
    console_url_flag: str = os.environ.get(
        "CONSOLE_URL_FLAG", "console.aws.amazon.com"
    ),
    object_url_flag: str = os.environ.get("OBJECT_URL_FLAG", "amazonaws.com"),
    default_region: str = os.environ.get(
        "DEFAULT_REGION", os.environ.get("S3_BUCKET_REGION", "us-east-1")
    ),
) -> str:
    """
    Given an S3 object URL, this function maps it to the corresponding AWS Console URL.

    Parameters:
        url (str): The S3 object URL to be mapped.
        is_folder (bool): Whether the object is a folder or not.
        console_url_flag (str, optional): The flag used in the AWS console URL. Defaults to "console.aws.amazon.com".
        object_url_flag (str, optional): The flag used in the S3 object URL. Defaults to "amazonaws.com".
        default_region (str, optional): The default region to use if the region is not specified in the URL. Defaults to "us-east-1".

    Returns:
        str: The AWS console URL corresponding to the input S3 object URL.

    Raises:
        ValueError: If the url is not in the expected format.

    Example:
        >>> map_object_url_to_console_url(url="https://s3.us-west-2.amazonaws.com/my-bucket/my-object", is_folder=True)
        'https://us-west-2.console.aws.amazon.com/s3/buckets/my-bucket?region=us-west-2&bucketType=general&prefix=my-object%2F&showversions=false'
    """
    # Check if the url contains the console_url_flag
    if console_url_flag in url:
        # If the console_url_flag is present, the url is already in AWS console URL form
        # Return the url as is
        return url

    # Check if the url contains the console_url_flag
    if not object_url_flag in url:
        raise ValueError(
            f"Invalid url received, object urls should contain '{object_url_flag}': ({url=})"
        )

    if not is_folder and url.endswith("/"):
        raise ValueError(
            f"Invalid url received, `{is_folder=}`, thus object urls should not end with '/': ({url=})"
        )

    url = url.rstrip("/")

    parsed_url: ParseResult = urlparse(url)
    url_splits: List[str] = parsed_url.netloc.split(".")

    # Handle unexpected case of region being ommitted from the url by returning the url as is
    if len(url_splits) < 5:
        url_splits.insert(2, default_region)

    bucket_name: str = url_splits[0]
    region: str = url_splits[2]

    object_key: str = parsed_url.path.lstrip("/")

    # Construct the AWS Console URL
    s3_console_url: str = (
        f"https://{region}.{console_url_flag}/s3/{'buckets' if is_folder else 'object'}/{bucket_name}"
        f"?region={region}&bucketType=general&prefix={quote((object_key + '/') if is_folder else object_key)}&showversions=false"
    )

    return s3_console_url


def map_console_url_to_object_url(
    url: str,
    is_folder: bool,
    console_url_flag: str = os.environ.get(
        "CONSOLE_URL_FLAG", "console.aws.amazon.com"
    ),
    object_url_flag: str = os.environ.get("OBJECT_URL_FLAG", "amazonaws.com"),
) -> str:
    """
    Given an AWS console URL, this function maps it to the corresponding S3 URL.

    Parameters:
        url (str): The AWS console URL to be mapped.
        is_folder (bool): Whether the object is a folder or not.
        console_url_flag (str, optional): The flag used in the AWS console URL. Defaults to "console.aws.amazon.com".
        object_url_flag (str, optional): The flag used in the S3 object URL. Defaults to ".amazonaws.com".

    Returns:
        str: The S3 object URL corresponding to the input AWS console URL.

    Example:
        >>> map_console_url_to_object_url(
        ...     "https://us-west-2.console.aws.amazon.com/s3/buckets/my-bucket?region=us-west-2&bucketType=general&prefix=my-object%2F&showversions=false"
        ... )
        'https://s3.us-west-2.amazonaws.com/my-bucket/my-object'
    """
    # Check if the url contains the object_url_flag
    if object_url_flag in url:
        # If the object_url_flag is present, the url is already in S3 object URL form
        # Return the url as is
        return url

    # Check if the url contains the console_url_flag
    if not console_url_flag in url:
        raise ValueError(
            f"Invalid url received, console urls should contain '{console_url_flag}': ({url=})"
        )

    s3_object_reference: S3ObjectReference = parse_s3_console_url(url=url)

    # Construct the S3 URL
    s3_object_url: str = construct_s3_object_url(
        bucket_name=s3_object_reference.bucket_name,
        region=s3_object_reference.region,
        object_key=s3_object_reference.key,
        is_folder=is_folder,
    )

    return s3_object_url
