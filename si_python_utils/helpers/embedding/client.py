from logging import Logger, getLogger
from typing import Optional

import httpx
from weaviate import WeaviateClient, connect_to_weaviate_cloud
from weaviate.classes.init import AdditionalConfig, Auth, Timeout
from weaviate.connect import ConnectionParams
from weaviate.exceptions import WeaviateGRPCUnavailableError

from si_python_utils.configs.weaviate_config import WeaviateConfig, get_weaviate_config
from si_python_utils.errors.weaviate_errors import (
    ClientNotReadyError,
    DeadClientError,
    WeaviateClientError,
)

# pylint: disable=logging-fstring-interpolation


def get_weaviate_client(
    weaviate_config: Optional[WeaviateConfig] = None,
    logger: Optional[Logger] = None,
) -> WeaviateClient:
    """
    Instantiate and return a Weaviate client with specified connection parameters and timeout.

    This function creates a Weaviate client using the provided connection parameters and
    timeout settings.
    It logs the process and any exceptions that occur during client instantiation.

    Args:
        weaviate_config (WeaviateConfig): The Weaviate configuration object.

    Returns:
        weaviate.WeaviateClient: The instantiated Weaviate client.

    Raises:
        WeaviateClientError: If an error occurs while instantiating the Weaviate client.
    """
    try:
        weaviate_config = weaviate_config or get_weaviate_config()
        logger = logger or getLogger(__name__)

        logger.info(
            f"Instantiating Weaviate client process started (use_weaviate_cloud_service={weaviate_config.use_weaviate_cloud_service}, timeout={weaviate_config.timeout})"
        )

        additional_config: AdditionalConfig = AdditionalConfig(
            timeout=Timeout(**weaviate_config.timeout.model_dump(mode="json"))
        )

        # Create Weaviate Client
        client: WeaviateClient
        with (
            connect_to_weaviate_cloud(
                cluster_url=weaviate_config.wcs_cluster_url,
                auth_credentials=Auth.api_key(weaviate_config.wcs_api_key),
                additional_config=additional_config,
            )  # Raises: weaviate.exceptions.WeaviateGRPCUnavailableError, httpx.ConnectTimeout
            if weaviate_config.use_weaviate_cloud_service
            else WeaviateClient(
                connection_params=ConnectionParams(
                    **weaviate_config.connection_params.model_dump(mode="json")
                ),
                additional_config=additional_config,
            )
        ) as client:
            if not client.is_live():
                raise DeadClientError(
                    details=f"Weaviate client is not live (use_weaviate_cloud_service={weaviate_config.use_weaviate_cloud_service}, timeout={weaviate_config.timeout}"
                )

            if not client.is_ready():
                raise ClientNotReadyError(
                    details=f"Weaviate client is not ready (use_weaviate_cloud_service={weaviate_config.use_weaviate_cloud_service}, timeout={weaviate_config.timeout}"
                )

        logger.info(
            f"Instantiating Weaviate client process successfully completed (use_weaviate_cloud_service={weaviate_config.use_weaviate_cloud_service}, timeout={weaviate_config.timeout})"
        )

        return client

    except (
        DeadClientError,
        ClientNotReadyError,
        WeaviateGRPCUnavailableError,
        httpx.ConnectTimeout,
    ) as e:
        raise WeaviateClientError(
            details=f"Error instantiating Weaviate client (use_weaviate_cloud_service={weaviate_config.use_weaviate_cloud_service}, timeout={weaviate_config.timeout}): {e}"
        ) from e

    except Exception as e:
        raise WeaviateClientError(
            details=f"Unexpected error instantiating Weaviate client (use_weaviate_cloud_service={weaviate_config.use_weaviate_cloud_service}, timeout={weaviate_config.timeout}): {e}"
        ) from e
