"""Tests against a running geo-service that serves MaxMind's test databases.

Set SMOKETEST_URI to the URL of the service, see the README. The service has to
trust the address the tests connect from as a proxy (TRUSTED_PROXIES).
"""

import os

import pytest
import requests
from jsonschema import validate

from geo_service.errors import InvalidRequestError
from geo_service.schemas import ASN_SCHEMA, CITY_SCHEMA, COUNTRY_SCHEMA
from geo_service.webservice import AsyncClient, Client

BASE_URL = os.getenv("SMOKETEST_URI", "http://127.0.0.1:8080")
SCHEMAS = {"asn": ASN_SCHEMA, "city": CITY_SCHEMA, "country": COUNTRY_SCHEMA}


def lookup(endpoint: str, query: str, headers: dict[str, str] | None = None) -> requests.Response:
    return requests.get(f"{BASE_URL}/api/v1/lookup/{endpoint}?{query}", headers=headers, timeout=10)


@pytest.mark.parametrize("path", ["/health/liveness", "/health/readiness"])
def test_health(path):
    response = requests.get(BASE_URL + path, timeout=10)

    assert response.status_code == 200
    assert response.text == "ok\n"


def test_unknown_path_is_404():
    assert requests.get(f"{BASE_URL}/nope", timeout=10).status_code == 404


@pytest.mark.parametrize("endpoint", SCHEMAS)
@pytest.mark.parametrize(
    "address",
    [
        "2.125.160.216",  # in the databases
        "2001:218::1",  # IPv6
        "::ffff:2.125.160.216",  # IPv4-mapped
        "192.0.2.1",  # in none of the databases
    ],
)
def test_lookup_matches_the_schema(endpoint, address):
    response = lookup(endpoint, f"address={address}")

    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert int(response.headers["X-GeoIP-Build"]) > 0
    assert response.json()["ip_address"] == address
    validate(response.json(), SCHEMAS[endpoint])


def test_missing_fields_are_unknown_or_null():
    data = lookup("city", "address=192.0.2.1").json()

    assert data["city"]["geoname_id"] is None
    assert data["city"]["names"]["en"] == "Unknown"
    assert data["location"]["latitude"] is None
    assert data["country"]["is_in_european_union"] == 0


@pytest.mark.parametrize("endpoint", SCHEMAS)
@pytest.mark.parametrize(
    "query",
    [
        "",
        "address=",
        "address=1.2.3",
        "address=256.1.1.1",
        "address=01.1.1.1",
        "address=1::2::3",
        "address=1:2:3:4:5:6:7:8:9",
        "address=1.2.3.4::",
        "address=1.1.1.1%0a",
        "address=1.1.1.1%22",
        "address=example.org",
        "address=1.1.1.1&address=2.2.2.2",
        "xaddress=1.1.1.1",
    ],
)
def test_invalid_input_is_400_json(endpoint, query):
    response = lookup(endpoint, query)

    assert response.status_code == 400
    assert response.headers["Content-Type"] == "application/json"
    assert response.json() == {"error": "Invalid Input", "success": False}


def test_other_arguments_are_ignored():
    assert lookup("asn", "x=1&address=1.128.0.0&y=2").json()["ip_address"] == "1.128.0.0"


def test_encoded_colons_are_accepted():
    assert lookup("asn", "address=2001%3A218%3A%3A1").json()["ip_address"] == "2001:218::1"


@pytest.mark.parametrize(
    "forwarded_for",
    ["2.125.160.216", "203.0.113.9, 2.125.160.216", "203.0.113.9, 2.125.160.216, 10.0.0.1"],
)
def test_me_is_the_last_untrusted_forwarded_address(forwarded_for):
    response = lookup("city", "address=me", {"X-Forwarded-For": forwarded_for})

    assert response.json()["ip_address"] == "2.125.160.216"


def test_me_without_forwarded_for_is_the_connecting_address():
    response = lookup("asn", "address=me")

    assert response.status_code == 200
    assert response.json()["ip_address"] not in ("", "me")


def test_client():
    with Client(BASE_URL) as client:
        assert client.asn("1.128.0.0").autonomous_system_number == 1221
        assert client.city("2.125.160.216").city.name == "Boxford"
        assert client.country("2.125.160.216").registered_country.iso_code == "FR"


def test_client_raises_invalid_request(monkeypatch):
    # The client validates addresses itself, so bypass that to reach the service
    monkeypatch.setattr(
        Client, "_uri", lambda self, path, _: f"{self._base_uri}/{path}?address=invalid"
    )

    with Client(BASE_URL) as client, pytest.raises(InvalidRequestError, match="Invalid Input"):
        client.asn("192.0.2.1")


@pytest.mark.asyncio
async def test_async_client():
    async with AsyncClient(BASE_URL) as client:
        assert (await client.asn("1.128.0.0")).autonomous_system_number == 1221
