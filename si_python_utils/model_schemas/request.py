import os
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import Any, Dict, List, Literal, Optional, Union

import requests
from pydantic import field_validator
from requests.exceptions import HTTPError, RequestException, Timeout

from si_python_utils.errors.request_errors import (
    InvalidAPIResponseError,
    UnsuccessfulAPIResponseError,
)

from .common import StrictBaseModel


class ServiceConnectionDetails(StrictBaseModel):
    protocol: Literal["http", "https"]
    host: str
    port: int
    timeout: int  # in seconds

    def base_url(self) -> str:
        return f"{self.protocol}://{self.host}:{self.port}"


class EndpointConfig(StrictBaseModel):
    connection: ServiceConnectionDetails
    endpoint: str

    @field_validator("endpoint")
    @classmethod
    def validate_endpoint_format(cls, v: str) -> str:
        if not v.startswith("/"):
            raise ValueError("`endpoint` must start with a '/'")

        return str(PurePosixPath(v))  # normalize to avoid '//' artifacts

    def build_url(self, *args: str, **kwargs: str) -> str:
        """
        Returns the full URL with (optional) additional path components by either:
        - Appending path segments (via *args)
        - Formatting path placeholders (via **kwargs)

        Example: endpoint="/download" + args=["db", "coll", "uid"] → /download/db/coll/uid
        """
        try:
            if kwargs:
                # Use str.format to fill in placeholders
                formatted_path = self.endpoint.format(**kwargs)
            else:
                formatted_path = str(PurePosixPath(self.endpoint).joinpath(*args))

            return f"{self.connection.base_url()}{formatted_path}"

        except KeyError as e:
            raise ValueError(f"Missing URL placeholder key: {e}") from e

    def get(
        self,
        *path_params_args: str,
        query_params: Optional[Dict[str, Any]] = None,
        logger: Optional[Logger] = None,
        return_json: bool = True,
        **path_params_kargs: str,
    ) -> Any:
        """
        Makes a GET request to the configured endpoint with optional path parameters.

        Args:
            *path_params_args: Optional subpaths to append to the endpoint (e.g., IDs).
            query_params: Optional dictionary of query parameters.
            **path_params_kargs: Optional subpaths to string formatted into the endpoint path (e.g., IDs).

        Returns:
            JSON response from the endpoint.

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        try:
            logger = logger or getLogger(__name__)

            url: str = self.build_url(*path_params_args, **path_params_kargs)
            logger.debug(f"GET {url} with query params: {query_params}")
            response: requests.Response = requests.get(
                url=url, params=query_params, timeout=self.connection.timeout
            )
            response.raise_for_status()

            return response.json() if return_json else response

        except (HTTPError, ConnectionError, Timeout) as e:
            raise UnsuccessfulAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

        except RequestException as e:
            raise InvalidAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

    def post_json(
        self,
        json_payload: Union[Dict[str, Any], List[Dict[str, Any]]],
        *path_params_args: str,
        query_params: Optional[Dict[str, Any]] = None,
        logger: Optional[Logger] = None,
        return_json: bool = True,
        **path_params_kargs: str,
    ) -> Any:
        """
        Makes a POST request to the configured endpoint with a JSON payload.

        Args:
            json_payload: The JSON payload to send in the request.
            *path_params_args: Optional subpaths to append to the endpoint (e.g., IDs).
            query_params: Optional dictionary of query parameters.
            **path_params_kargs: Optional subpaths to string formatted into the endpoint path (e.g., IDs).

        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        try:
            logger = logger or getLogger(__name__)

            url: str = self.build_url(*path_params_args, **path_params_kargs)

            payload_summary = (
                {k: type(v).__name__ for k, v in json_payload.items()}
                if isinstance(json_payload, dict)
                else {}
            )

            logger.debug(
                f"POST {url} with payload: {payload_summary} and query params: {query_params}"
            )
            response: requests.Response = requests.post(
                url=url,
                json=json_payload,
                params=query_params,
                timeout=self.connection.timeout,
            )
            response.raise_for_status()

            return response.json() if return_json else response

        except (HTTPError, ConnectionError, Timeout) as e:
            raise UnsuccessfulAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

        except RequestException as e:
            raise InvalidAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

    def post_list(
        self,
        list_payload: Union[List[Dict[str, Any]], List[str]],
        *path_params_args: str,
        query_params: Optional[Dict[str, Any]] = None,
        logger: Optional[Logger] = None,
        return_json: bool = True,
        **path_params_kargs: str,
    ) -> Any:
        """
        Makes a POST request to the configured endpoint with a list payload.

        Args:
            list_payload: The list payload to send in the request.
            *path_params_args: Optional subpaths to append to the endpoint (e.g., IDs).
            query_params: Optional dictionary of query parameters.
            **path_params_kargs: Optional subpaths to string formatted into the endpoint path (e.g., IDs).

        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        try:
            logger = logger or getLogger(__name__)

            url: str = self.build_url(*path_params_args, **path_params_kargs)

            payload_summary = (
                f"Payload length: {len(list_payload)}"
                if isinstance(list_payload, list)
                else ""
            )

            logger.debug(
                f"POST {url} with payload: {payload_summary} and query params: {list_payload}"
            )
            response: requests.Response = requests.post(
                url=url,
                json=list_payload,
                params=query_params,
                timeout=self.connection.timeout,
            )
            response.raise_for_status()

            return response.json() if return_json else response

        except (HTTPError, ConnectionError, Timeout) as e:
            raise UnsuccessfulAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

        except RequestException as e:
            raise InvalidAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

    def delete(
        self,
        *path_params_args: str,
        query_params: Optional[Dict[str, Any]] = None,
        logger: Optional[Logger] = None,
        return_json: bool = True,
        **path_params_kargs: str,
    ) -> Any:
        """
        Makes a DELETE request to the configured endpoint with optional path parameters.

        Args:
            *path_params_args: Optional subpaths to append to the endpoint (e.g., IDs).
            query_params: Optional dictionary of query parameters.
            **path_params_kargs: Optional subpaths to string formatted into the endpoint path (e.g., IDs).

        Returns:
            JSON response

        Raises:
            UnsuccessfulAPIResponseError
            InvalidAPIResponseError
        """
        try:
            logger = logger or getLogger(__name__)

            url: str = self.build_url(*path_params_args, **path_params_kargs)
            logger.debug(f"DELETE {url} with query params: {query_params}")
            response: requests.Response = requests.delete(
                url=url, params=query_params, timeout=self.connection.timeout
            )
            response.raise_for_status()

            return response.json() if return_json else response

        except (HTTPError, ConnectionError, Timeout) as e:
            raise UnsuccessfulAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e

        except RequestException as e:
            raise InvalidAPIResponseError(
                details=str(e), status_code=getattr(e.response, "status_code", 502)
            ) from e


def get_service_connection_details(prefix: str) -> ServiceConnectionDetails:
    return ServiceConnectionDetails(
        protocol=os.environ.get(f"{prefix}_PROTOCOL", "http"),
        host=os.environ.get(f"{prefix}_HOST", "0.0.0.0"),
        port=int(os.environ[f"{prefix}_PORT"]),
        timeout=int(os.environ.get(f"{prefix}_TIMEOUT", 30)),
    )
