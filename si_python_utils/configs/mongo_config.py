import os
from typing import Optional, Union

from pydantic import BaseModel

from si_python_utils.model_schemas.common import StrictBaseModel
from si_python_utils.model_schemas.request import (
    EndpointConfig,
    ServiceConnectionDetails,
    get_service_connection_details,
)


class MongoConfig(BaseModel):
    uri: str
    username: str
    password: str
    serverless_instance_name: str
    server_api_version: str


class LocalMongoConfig(BaseModel):
    uri: str = "mongodb://{host}:{port}/"
    host: str
    port: str


class DatabaseConfig(BaseModel):
    database_name: str


class CollectionConfig(BaseModel):
    collection_name: str


class MongoConnectionDetails(StrictBaseModel):
    username: str
    password: str
    serverless_instance_name: int
    timeout: int  # in seconds

    def base_url(self) -> str:
        return (
            f"mongodb://{self.username}:{self.password}"
            f"@{self.serverless_instance_name}.mongodb.net/"
        )


class LibraryServiceConfig(StrictBaseModel):
    upload_document: EndpointConfig
    update_document: EndpointConfig
    update_documents: EndpointConfig
    download_document_by_uid: EndpointConfig
    download_documents_by_filter: EndpointConfig
    download_single_document_collection_document: EndpointConfig
    delete_document_by_uid: EndpointConfig


def get_mongo_config(local: bool = False) -> Union[MongoConfig, LocalMongoConfig]:
    return (
        MongoConfig(
            uri=os.environ.get("MONGO_URI"),
            username=os.environ.get("MONGO_USERNAME"),
            password=os.environ.get("MONGO_PASSWORD"),
            serverless_instance_name=os.environ.get("MONGO_SERVERLESS_INSTANCE_NAME"),
            server_api_version=os.environ.get("SERVER_API_VERSION", "1"),
        )
        if not local
        else LocalMongoConfig(
            host=os.environ.get("MONGO_HOST"),
            port=os.environ.get("MONGO_PORT"),
        )
    )


def get_database_config() -> DatabaseConfig:
    return DatabaseConfig(
        database_name=os.environ.get("MONGO_DATABASE_NAME", "default_db")
    )


def get_library_collection_config() -> CollectionConfig:
    return CollectionConfig(
        collection_name=os.environ.get("MONGO_LIBRARY_COLLECTION_NAME", "library")
    )


def get_library_service_config(
    conn: Optional[ServiceConnectionDetails] = None,
) -> LibraryServiceConfig:
    prefix: str = "LIBRARY"

    conn: ServiceConnectionDetails = conn or get_service_connection_details(prefix)

    return LibraryServiceConfig(
        upload_document=EndpointConfig(
            connection=conn,
            endpoint="/upload/document/{database_name}/{collection_name}",
        ),
        update_document=EndpointConfig(
            connection=conn,
            endpoint="/update/document/{database_name}/{collection_name}",
        ),
        update_documents=EndpointConfig(
            connection=conn,
            endpoint="/update/documents/{database_name}/{collection_name}",
        ),
        download_document_by_uid=EndpointConfig(
            connection=conn,
            endpoint="/download/document/{database_name}/{collection_name}/{uid}",
        ),
        download_documents_by_filter=EndpointConfig(
            connection=conn,
            endpoint="/download/documents/{database_name}/{collection_name}",
        ),
        download_single_document_collection_document=EndpointConfig(
            connection=conn,
            endpoint="/download/single/{database_name}/{collection_name}",
        ),
        delete_document_by_uid=EndpointConfig(
            connection=conn,
            endpoint="/delete/document/{database_name}/{collection_name}/{uid_name}/{uid}",
        ),
    )
