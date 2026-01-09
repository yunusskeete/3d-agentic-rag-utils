import os
from typing import Optional, Union

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.server_api import ServerApi

from si_python_utils.configs.mongo_config import (
    CollectionConfig,
    DatabaseConfig,
    LocalMongoConfig,
    MongoConfig,
    get_database_config,
    get_library_collection_config,
    get_mongo_config,
)


def get_mongo_client() -> MongoClient:
    return _get_mongo_client()


def _get_mongo_client(
    local: Optional[bool] = None,
    mongo_config: Optional[Union[MongoConfig, LocalMongoConfig]] = None,
) -> MongoClient:
    local = (
        local
        if local is not None
        else (os.environ.get("LOCAL_MONGO_INSTANCE", "false").lower() == "true")
    )
    mongo_config = mongo_config or get_mongo_config(local=local)

    # Create MongoDB Client (containing databases)
    mongo_client: MongoClient = (
        MongoClient(
            mongo_config.uri.format(
                username=mongo_config.username,
                password=mongo_config.password,
                serverless_instance_name=mongo_config.serverless_instance_name,
            ),
            server_api=ServerApi(str(mongo_config.server_api)),
        )
        if not local
        else MongoClient(
            mongo_config.uri.format(
                host=mongo_config.host,
                port=mongo_config.port,
            )
        )
    )

    if mongo_client is None:
        raise ConnectionError("Error connecting to MongoDB Server")

    return mongo_client


def get_mongo_database(
    local: Optional[bool] = None,
    client: Optional[MongoClient] = None,
    db_config: Optional[DatabaseConfig] = None,
) -> Database:
    local = (
        local
        if local is not None
        else (os.environ.get("LOCAL_MONGO_INSTANCE", "false").lower() == "true")
    )
    client = client or _get_mongo_client(local=local)
    db_config = db_config or get_database_config()

    return client[db_config.database_name]


def get_library_collection(
    local: Optional[bool] = None,
    db: Optional[Database] = None,
    config: Optional[CollectionConfig] = None,
) -> Collection:
    local = (
        local
        if local is not None
        else (os.environ.get("LOCAL_MONGO_INSTANCE", "false").lower() == "true")
    )
    db = db or get_mongo_database(local=local)
    config = config or get_library_collection_config()

    return db[config.collection_name]
