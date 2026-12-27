"""
Client API for geo-service
==========================

``Client`` and ``AsyncClient`` look up an address with the ``city``, ``country``
and ``asn`` methods. Each returns a model class from :py:mod:`geo_service.models`,
which contains the record classes from :py:mod:`geo_service.records`.

"""

import ipaddress
import json
from typing import Any, cast

import aiohttp
import aiohttp.http
import requests
import requests.utils

from geo_service.errors import GeoIP2Error, HTTPError, InvalidRequestError
from geo_service.models import ASN, City, Country
from geo_service.types import IPAddress

_AIOHTTP_UA = f"GeoService-Python-Client {aiohttp.http.SERVER_SOFTWARE}"
_REQUEST_UA = f"GeoService-Python-Client {requests.utils.default_user_agent()}"


class BaseClient:
    _locales: list[str]
    _timeout: float

    def __init__(
        self,
        base_url: str,
        locales: list[str] | None,
        timeout: float,
    ) -> None:
        """Construct a Client."""

        if locales is None:
            locales = ["en"]

        self._locales = locales
        self._base_uri = base_url.rstrip("/") + "/api/v1/lookup"
        self._timeout = timeout

    def _uri(self, path: str, ip_address: IPAddress) -> str:
        address = "me" if ip_address == "me" else str(ipaddress.ip_address(ip_address))

        return f"{self._base_uri}/{path}?address={address}"

    @staticmethod
    def _handle_success(body: str, uri: str) -> Any:
        body = body.strip()

        try:
            if not body.startswith("{") or not body.endswith("}"):
                raise ValueError(f"Invalid JSON body: {body}")

            return json.loads(body)

        except ValueError as ex:
            raise GeoIP2Error(
                f"Received a 200 response for {uri}"
                " but could not decode the response as "
                "JSON: " + ", ".join(ex.args),
                200,
                uri,
            ) from ex

    def _exception_for_error(
        self, status: int, content_type: str, body: str, uri: str
    ) -> GeoIP2Error:
        if 400 <= status < 500:
            return self._exception_for_4xx_status(status, content_type, body, uri)

        if 500 <= status < 600:
            return self._exception_for_5xx_status(status, uri, body)

        return self._exception_for_non_200_status(status, uri, body)

    def _exception_for_4xx_status(
        self, status: int, content_type: str, body: str, uri: str
    ) -> GeoIP2Error:
        if not body:
            return HTTPError(
                f"Received a {status} error for {uri} with no body.",
                status,
                uri,
                body,
            )

        if content_type.find("json") == -1:
            return HTTPError(
                f"Received a {status} for {uri} with the following body: {body}",
                status,
                uri,
                body,
            )

        try:
            body = body.strip()

            if not body.startswith("{") or not body.endswith("}"):
                raise ValueError("Invalid JSON")

            decoded_body = json.loads(body)
        except ValueError as ex:
            return HTTPError(
                f"Received a {status} error for {uri} but it did not include "
                + "the expected JSON body: "
                + ", ".join(ex.args),
                status,
                uri,
                body,
            )

        if "error" in decoded_body or not decoded_body.get("success"):
            return self._exception_for_web_service_error(decoded_body.get("error"), status, uri)

        return HTTPError(
            "Response contains JSON but it does not specify code or error keys",
            status,
            uri,
            body,
        )

    @staticmethod
    def _exception_for_web_service_error(
        message: str, status: int, uri: str
    ) -> InvalidRequestError:
        return InvalidRequestError(message, status, uri)

    @staticmethod
    def _exception_for_5xx_status(status: int, uri: str, body: str | None) -> HTTPError:
        return HTTPError(
            f"Received a server error ({status}) for {uri}",
            status,
            uri,
            body,
        )

    @staticmethod
    def _exception_for_non_200_status(status: int, uri: str, body: str | None) -> HTTPError:
        return HTTPError(
            f"Received a very surprising HTTP status ({status}) for {uri}",
            status,
            uri,
            body,
        )


class AsyncClient(BaseClient):
    """An async GeoService client.

    The following keyword arguments are accepted:

    :param base_url: The URL of the geo-service, without the API path, e.g.
      ``https://geo.example.org``.

    :param locales: This is list of locale codes. This argument will be
      passed on to record classes to use when their name properties are
      called. The default value is ['en'].

      The order of the locales is significant. When a record class has
      multiple names (country, city, etc.), its name property will return
      the name in the first locale that has one.

      Note that the only locale which is always present in the GeoService
      data is "en". If you do not include this locale, the name property
      may end up returning None even when the record has an English name.

      Currently, the valid locale codes are:

      * de -- German
      * en -- English names may still include accented characters if that is
        the accepted spelling in English. In other words, English does not
        mean ASCII.
      * es -- Spanish
      * fr -- French
      * ja -- Japanese
      * pt-BR -- Brazilian Portuguese
      * ru -- Russian
      * zh-CN -- Simplified Chinese.

    :param timeout: The timeout in seconds to use when waiting on the request.
      This sets both the connect timeout and the read timeout. The default is
      60.

    :param proxy: The URL of an HTTP proxy to use. It may optionally include
      a basic auth username and password, e.g.,
      ``https://username:password@host:port``.

    """

    _existing_session: aiohttp.ClientSession
    _proxy: str | None

    def __init__(
        self,
        base_url: str,
        locales: list[str] | None = None,
        timeout: float = 60,
        proxy: str | None = None,
    ) -> None:
        super().__init__(
            base_url,
            locales,
            timeout,
        )
        self._proxy = proxy

    async def city(self, ip_address: IPAddress = "me") -> City:
        """Call the GeoService City endpoint with the specified IP.

        :param ip_address: IPv4 or IPv6 address as a string. If no
           address is provided, the address that the web service is
           called from will be used.

        :returns: :py:class:`geo_service.models.City` object

        """

        return cast(City, await self._response_for("city", City, ip_address))

    async def country(self, ip_address: IPAddress = "me") -> Country:
        """Call the GeoService Country endpoint with the specified IP.

        :param ip_address: IPv4 or IPv6 address as a string. If no address
          is provided, the address that the web service is called from will
          be used.

        :returns: :py:class:`geo_service.models.Country` object

        """

        return cast(
            Country,
            await self._response_for("country", Country, ip_address),
        )

    async def asn(self, ip_address: IPAddress = "me") -> ASN:
        """Call the GeoService ASN endpoint with the specified IP.

        :param ip_address: IPv4 or IPv6 address as a string. If no address
          is provided, the address that the web service is called from will
          be used.

        :returns: :py:class:`geo_service.models.ASN` object

        """
        return cast(ASN, await self._response_for("asn", ASN, ip_address))

    async def _session(self) -> aiohttp.ClientSession:
        if not hasattr(self, "_existing_session"):
            self._existing_session = aiohttp.ClientSession(
                headers={"Accept": "application/json", "User-Agent": _AIOHTTP_UA},
                timeout=aiohttp.ClientTimeout(total=self._timeout),
            )

        return self._existing_session

    async def _response_for(
        self,
        path: str,
        model_class: type[City] | type[Country] | type[ASN],
        ip_address: IPAddress,
    ) -> Country | City | ASN:
        uri = self._uri(path, ip_address)
        session = await self._session()

        async with await session.get(uri, proxy=self._proxy) as response:
            status = response.status
            content_type = response.content_type
            body = await response.text()

            if status != 200:
                raise self._exception_for_error(status, content_type, body, uri)

            decoded_body = self._handle_success(body, uri)

            return model_class(decoded_body, locales=self._locales)

    async def close(self) -> None:
        """Close underlying session

        This will close the session and any associated connections.
        """

        if hasattr(self, "_existing_session"):
            await self._existing_session.close()

    async def __aenter__(self) -> "AsyncClient":
        return self

    async def __aexit__(self, exc_type: None, exc_value: None, traceback: None) -> None:
        await self.close()


class Client(BaseClient):
    """A synchronous GeoService client.

    The following keyword arguments are accepted:

    :param base_url: The URL of the geo-service, without the API path, e.g.
      ``https://geo.example.org``.

    :param locales: This is list of locale codes. This argument will be
      passed on to record classes to use when their name properties are
      called. The default value is ['en'].

      The order of the locales is significant. When a record class has
      multiple names (country, city, etc.), its name property will return
      the name in the first locale that has one.

      Note that the only locale which is always present in the GeoService
      data is "en". If you do not include this locale, the name property
      may end up returning None even when the record has an English name.

      Currently, the valid locale codes are:

      * de -- German
      * en -- English names may still include accented characters if that is
        the accepted spelling in English. In other words, English does not
        mean ASCII.
      * es -- Spanish
      * fr -- French
      * ja -- Japanese
      * pt-BR -- Brazilian Portuguese
      * ru -- Russian
      * zh-CN -- Simplified Chinese.

    :param timeout: The timeout in seconds to use when waiting on the request.
      This sets both the connect timeout and the read timeout. The default is
      60.

    :param proxy: The URL of an HTTP proxy to use. It may optionally include
      a basic auth username and password, e.g.,
      ``https://username:password@host:port``.

    """

    _session: requests.Session
    _proxies: dict[str, str] | None

    def __init__(
        self,
        base_url: str,
        locales: list[str] | None = None,
        timeout: float = 60,
        proxy: str | None = None,
    ) -> None:
        super().__init__(base_url, locales, timeout)
        self._session = requests.Session()
        self._session.headers["Accept"] = "application/json"
        self._session.headers["User-Agent"] = _REQUEST_UA

        if proxy is None:
            self._proxies = None
        else:
            self._proxies = {"http": proxy, "https": proxy}

    def city(self, ip_address: IPAddress = "me") -> City:
        """Call the GeoService City endpoint with the specified IP.

        :param ip_address: IPv4 or IPv6 address as a string. If no
           address is provided, the address that the web service is
           called from will be used.

        :returns: :py:class:`geo_service.models.City` object

        """

        return cast(City, self._response_for("city", City, ip_address))

    def country(self, ip_address: IPAddress = "me") -> Country:
        """Call the GeoService Country endpoint with the specified IP.

        :param ip_address: IPv4 or IPv6 address as a string. If no address
          is provided, the address that the web service is called from will
          be used.

        :returns: :py:class:`geo_service.models.Country` object

        """

        return cast(Country, self._response_for("country", Country, ip_address))

    def asn(self, ip_address: IPAddress = "me") -> ASN:
        """Call the GeoService ASN endpoint with the specified IP.

        :param ip_address: IPv4 or IPv6 address as a string. If no address
          is provided, the address that the web service is called from will
          be used.

        :returns: :py:class:`geo_service.models.ASN` object
        """
        return cast(ASN, self._response_for("asn", ASN, ip_address))

    def _response_for(
        self,
        path: str,
        model_class: type[ASN] | type[City] | type[Country],
        ip_address: IPAddress,
    ) -> Country | City | ASN:

        uri = self._uri(path, ip_address)
        response = self._session.get(uri, proxies=self._proxies, timeout=self._timeout)
        status = response.status_code
        content_type = response.headers["Content-Type"]
        body = response.text

        if status != 200:
            raise self._exception_for_error(status, content_type, body, uri)

        decoded_body = self._handle_success(body, uri)

        return model_class(decoded_body, locales=self._locales)

    def close(self) -> None:
        """Close underlying session

        This will close the session and any associated connections.
        """
        self._session.close()

    def __enter__(self) -> "Client":
        return self

    def __exit__(self, exc_type: None, exc_value: None, traceback: None) -> None:
        self.close()
