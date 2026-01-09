import os
from typing import Optional, Union

import boto3

from si_python_utils.configs.s3_config import LocalS3Config, S3Config, get_s3_config


def get_s3_client() -> boto3.client:
    return _get_s3_client()


def _get_s3_client(
    local: Optional[bool] = None,
    s3_config: Optional[Union[S3Config, LocalS3Config]] = None,
) -> boto3.client:
    local = (
        local
        if local is not None
        else (os.environ.get("LOCAL_S3_INSTANCE", "false").lower() == "true")
    )
    s3_config = s3_config or get_s3_config(local=local)

    # Create AWS S3 Client
    return (
        boto3.client(
            s3_config.service_name,
            aws_access_key_id=s3_config.aws_access_key_id,
            aws_secret_access_key=s3_config.aws_secret_access_key,
        )
        if not local
        else boto3.client(
            s3_config.service_name,
            endpoint_url=s3_config.uri.format(
                host=s3_config.host,
                port=s3_config.port,
            ),
            region_name=os.environ.get("S3_BUCKET_REGION"),
        )
    )
