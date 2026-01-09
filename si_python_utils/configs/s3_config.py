import os
from typing import Optional, Union

from si_python_utils.model_schemas.common import StrictBaseModel
from si_python_utils.model_schemas.request import (
    EndpointConfig,
    ServiceConnectionDetails,
    get_service_connection_details,
)


class S3Config(StrictBaseModel):
    service_name: str
    aws_access_key_id: Optional[str]
    aws_secret_access_key: Optional[str]


class LocalS3Config(StrictBaseModel):
    service_name: str
    uri: str = "http://{host}:{port}/"
    host: str
    port: int


class S3BucketConfig(StrictBaseModel):
    bucket_name: str
    region: str


class S3TransferConfig(StrictBaseModel):
    multipart_threshold: int
    multipart_chunksize: int
    max_concurrency: int


class StorageServiceConfig(StrictBaseModel):
    upload_file: EndpointConfig
    upload_folder: EndpointConfig
    download_file: EndpointConfig
    download_folder: EndpointConfig
    get_s3_objects_details: EndpointConfig
    delete_file: EndpointConfig
    delete_folder: EndpointConfig


def get_s3_config(local: bool = False) -> Union[S3Config, LocalS3Config]:
    service_name: str = "s3"

    return (
        S3Config(
            service_name=service_name,
            aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
        )
        if not local
        else LocalS3Config(
            service_name=service_name,
            host=os.environ.get("S3_HOST"),
            port=int(os.environ.get("S3_PORT")),
        )
    )


def get_s3_bucket_config() -> S3BucketConfig:
    return S3BucketConfig(
        bucket_name=os.environ.get("S3_BUCKET_NAME"),
        region=os.environ.get("S3_BUCKET_REGION"),
    )


def get_s3_transfer_config() -> S3TransferConfig:
    return S3TransferConfig(
        multipart_threshold=(
            int(os.environ.get("MULTIPART_THRESHOLD_MB")) * 1024 * 1024
        ),
        multipart_chunksize=(
            int(os.environ.get("MULTIPART_CHUNKSIZE_MB")) * 1024 * 1024
        ),
        max_concurrency=(int(os.environ.get("MAX_CONCURRENCY"))),
    )


def get_storage_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> StorageServiceConfig:
    prefix: str = "STORAGE"

    conn: ServiceConnectionDetails = conn or get_service_connection_details(prefix)

    return StorageServiceConfig(
        upload_file=EndpointConfig(
            connection=conn,
            endpoint="/upload/file",
        ),
        upload_folder=EndpointConfig(
            connection=conn,
            endpoint="/upload/folder",
        ),
        download_file=EndpointConfig(
            connection=conn,
            endpoint="/download/file",
        ),
        download_folder=EndpointConfig(
            connection=conn,
            endpoint="/download/folder",
        ),
        get_s3_objects_details=EndpointConfig(
            connection=conn,
            endpoint="/details/objects",
        ),
        delete_file=EndpointConfig(
            connection=conn,
            endpoint="/delete/file",
        ),
        delete_folder=EndpointConfig(
            connection=conn,
            endpoint="/delete/folder",
        ),
    )
