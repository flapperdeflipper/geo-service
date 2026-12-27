from collections import defaultdict

import pytest
from pytest_httpserver import HeaderValueMatcher

import geo_service
import geo_service.models
import geo_service.records
from geo_service.errors import GeoIP2Error, HTTPError, InvalidRequestError
from geo_service.webservice import Client

country_data = {
    "success": True,
    "ip_address": "1.2.3.4",
    "continent": {"code": "NA", "geoname_id": 42, "names": {"en": "North America"}},
    "country": {
        "geoname_id": 1,
        "iso_code": "US",
        "names": {"en": "United States of America"},
    },
    "registered_country": {
        "geoname_id": 2,
        "is_in_european_union": True,
        "iso_code": "DE",
        "names": {"en": "Germany"},
    },
}

asn_data = {
    "success": True,
    "ip_address": "1.2.3.4",
    "autonomous_system_organization": "AWESOME-02",
    "autonomous_system_number": 42,
}


def test_country_ok(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.2.3.4", method="GET"
    ).respond_with_json(
        country_data,
        status=200,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    country = client.country("1.2.3.4")

    assert type(country) is geo_service.models.Country, "return value of client.country"
    assert country.continent.geoname_id == 42, "continent geoname_id is 42"
    assert country.continent.code == "NA", "continent code is NA"
    assert country.continent.name == "North America", "continent name is North America"
    assert country.country.geoname_id == 1, "country geoname_id is 1"
    assert country.country.is_in_european_union is False, "country is_in_european_union is False"

    assert country.country.iso_code == "US", "country iso_code is US"
    assert country.country.names == {"en": "United States of America"}, "country names"
    assert country.country.name == "United States of America", (
        "country name is United States of America"
    )
    assert country.registered_country.is_in_european_union is True, (
        "registered_country is_in_european_union is True"
    )
    assert country.raw == country_data, "raw response is correct"


def test_city_ok(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/city", query_string="address=1.2.3.4", method="GET"
    ).respond_with_json(
        country_data,
        status=200,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    city = client.city("1.2.3.4")

    assert type(city) is geo_service.models.City, "return value of client.city"

    assert city.continent.geoname_id == 42, "continent geoname_id is 42"
    assert city.continent.code == "NA", "continent code is NA"
    assert city.continent.name == "North America", "continent name is North America"
    assert city.country.geoname_id == 1, "country geoname_id is 1"
    assert city.country.is_in_european_union is False, "country is_in_european_union is False"

    assert city.country.iso_code == "US", "country iso_code is US"
    assert city.country.names == {"en": "United States of America"}, "country names"
    assert city.country.name == "United States of America", (
        "country name is United States of America"
    )
    assert city.registered_country.is_in_european_union is True, (
        "registered_country is_in_european_union is True"
    )
    assert city.raw == country_data, "raw response is correct"


def test_asn_ok(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/asn", query_string="address=1.2.3.4", method="GET"
    ).respond_with_json(
        asn_data,
        status=200,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))
    asn = client.asn("1.2.3.4")

    assert type(asn) is geo_service.models.ASN, "return value of client.asn"
    assert asn.autonomous_system_organization == "AWESOME-02", (
        "autonomous_system_organization is AWESOME-02"
    )
    assert asn.autonomous_system_number == 42, "autonomous_system_number is 42"


def test_me(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=me", method="GET"
    ).respond_with_json(
        country_data,
        status=200,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    assert type(client.country()) is geo_service.models.Country, "country() returns Country object"
    assert type(client.country("me")) is geo_service.models.Country, (
        "country() returns Country object"
    )


def test_200_error(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.1.1.1", method="GET"
    ).respond_with_json("", status=200, content_type="application/json; charset=UTF-8; version=1.0")

    client = Client(httpserver.url_for("/"))

    with pytest.raises(GeoIP2Error, match="could not decode the response as JSON"):
        client.country("1.1.1.1")


def test_bad_ip_address(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=me", method="GET"
    ).respond_with_json(
        country_data,
        status=200,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(ValueError, match="'1.2.3' does not appear to be an IPv4 or IPv6 address"):
        client.country("1.2.3")


def test_no_body_error(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.2.3.7", method="GET"
    ).respond_with_json(
        "",
        status=400,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(HTTPError, match="Received a 400 error for .*"):
        client.country("1.2.3.7")


def test_weird_body_error(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.2.3.8", method="GET"
    ).respond_with_json(
        {"wierd": 42},
        status=400,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(InvalidRequestError, match="(None, 400, .*)"):
        client.country("1.2.3.8")


def test_bad_body_error(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.2.3.9", method="GET"
    ).respond_with_json(
        "bad body",
        status=400,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(HTTPError, match="it did not include the expected JSON body"):
        client.country("1.2.3.9")


def test_500_error(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.2.3.10", method="GET"
    ).respond_with_json(
        "",
        status=500,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(HTTPError, match="Received a server error .500. for"):
        client.country("1.2.3.10")


def test_300_error(httpserver):
    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string="address=1.2.3.11", method="GET"
    ).respond_with_json(
        "",
        status=300,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(HTTPError, match="Received a very surprising HTTP status .300. for"):
        client.country("1.2.3.11")


def test_unknown_error(httpserver):
    msg = "Unknown error type"
    ip = "1.2.3.19"
    body = {"error": msg, "success": False}

    httpserver.expect_request(
        uri="/api/v1/lookup/country", query_string=f"address={ip}", method="GET"
    ).respond_with_json(
        body,
        status=400,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    with pytest.raises(InvalidRequestError, match=msg):
        client.country(ip)


def test_request(httpserver):
    def user_agent_compare(actual: str, expected: str) -> bool:
        if actual is None:
            return False

        return actual.startswith("GeoService-Python-Client")

    httpserver.expect_request(
        uri="/api/v1/lookup/country",
        query_string="address=1.2.3.4",
        method="GET",
        headers={
            "Accept": "application/json",
            "User-Agent": "GeoService-Python-Client",
        },
        header_value_matcher=HeaderValueMatcher(
            defaultdict(
                lambda: HeaderValueMatcher.default_header_value_matcher,
                {"User-Agent": user_agent_compare},
            )
        ),
    ).respond_with_json(
        country_data,
        status=200,
        content_type="application/json; charset=UTF-8; version=1.0",
    )

    client = Client(httpserver.url_for("/"))

    client.country("1.2.3.4")


def test_base_url_scheme_and_trailing_slash():
    assert Client("http://geo.example.org/")._base_uri == "http://geo.example.org/api/v1/lookup"


def test_proxy_is_used_for_http_and_https():
    client = Client("http://geo.example.org", proxy="http://proxy.example.org:3128")

    assert client._proxies is not None
    assert set(client._proxies) == {"http", "https"}
