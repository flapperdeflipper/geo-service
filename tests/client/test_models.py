#!/usr/bin/env python

import geo_service.models
import geo_service.records

raw_country_data = {
    "success": True,
    "ip_address": "1.2.3.4",
    "continent": {
        "code": "NA",
        "geoname_id": 42,
        "names": {"en": "North America"},
    },
    "country": {
        "geoname_id": 1,
        "iso_code": "US",
        "names": {"en": "United States of America"},
    },
    "registered_country": {
        "geoname_id": 2,
        "iso_code": "CA",
        "names": {"en": "Canada"},
    },
}


raw_asn_data = {
    "success": True,
    "ip_address": "1.2.3.4",
    "autonomous_system_organization": "AWESOME-02",
    "autonomous_system_number": 42,
}


def test_city_full():
    model = geo_service.models.City(raw_country_data)

    assert type(model) is geo_service.models.City, "geo_service.models.City object"
    assert type(model.city) is geo_service.records.City, "geo_service.records.City object"
    assert type(model.continent) is geo_service.records.Continent, (
        "geo_service.records.Continent object"
    )
    assert type(model.country) is geo_service.records.Country, "geo_service.records.Country object"
    assert type(model.registered_country) is geo_service.records.Country, (
        "geo_service.records.Country object"
    )
    assert type(model.location) is geo_service.records.Location, (
        "geo_service.records.Location object"
    )

    assert model.raw == raw_country_data, "raw method returns raw input"
    assert model.continent.geoname_id == 42, "continent geoname_id is 42"
    assert model.continent.code == "NA", "continent code is NA"
    assert model.continent.names == {"en": "North America"}, "continent names is correct"
    assert model.continent.name == "North America", "continent name is correct"
    assert model.country.geoname_id == 1, "country geoname_id is 1"
    assert model.country.iso_code == "US", "country iso_code is US"
    assert model.country.names == {"en": "United States of America"}, "country names is correct"
    assert model.country.name == "United States of America", "country name is correct"
    assert model.registered_country.iso_code == "CA", "registered_country iso_code is CA"
    assert model.registered_country.names == {"en": "Canada"}, "registered_country names is correct"
    assert model.registered_country.name == "Canada", "registered_country name is correct"


def test_country_full():
    model = geo_service.models.Country(raw_country_data)

    assert type(model) is geo_service.models.Country, "geo_service.models.County object"
    assert type(model.country) is geo_service.records.Country, "geo_service.records.Country object"
    assert type(model.continent) is geo_service.records.Continent, (
        "geo_service.records.Continent object"
    )
    assert type(model.registered_country) is geo_service.records.Country, (
        "geo_service.records.Country object"
    )

    assert model.raw == raw_country_data, "raw method returns raw input"
    assert model.continent.geoname_id == 42, "continent geoname_id is 42"
    assert model.continent.code == "NA", "continent code is NA"
    assert model.continent.names == {"en": "North America"}, "continent names is correct"
    assert model.continent.name == "North America", "continent name is correct"
    assert model.country.geoname_id == 1, "country geoname_id is 1"
    assert model.country.iso_code == "US", "country iso_code is US"
    assert model.country.names == {"en": "United States of America"}, "country names is correct"
    assert model.country.name == "United States of America", "country name is correct"
    assert model.registered_country.iso_code == "CA", "registered_country iso_code is CA"
    assert model.registered_country.names == {"en": "Canada"}, "registered_country names is correct"
    assert model.registered_country.name == "Canada", "registered_country name is correct"


def test_asn_full():
    model = geo_service.models.ASN(raw_asn_data)

    assert type(model) is geo_service.models.ASN, "geo_service.models.ASN object"
    assert model.raw == raw_asn_data, "raw method returns raw input"
    assert model.autonomous_system_number == 42, "autonomous_system_number is 42"
    assert model.autonomous_system_organization == "AWESOME-02", (
        "autonomous_system_organization is AWESOME-02"
    )


def test_unknown_keys():
    raw_invalid_data = {
        "city": {"invalid": 0},
        "continent": {
            "invalid": 0,
            "names": {"invalid": 0},
        },
        "country": {
            "invalid": 0,
            "names": {"invalid": 0},
        },
        "location": {"invalid": 0},
        "postal": {"invalid": 0},
        "subdivisions": [
            {
                "invalid": 0,
                "names": {
                    "invalid": 0,
                },
            },
        ],
        "registered_country": {
            "invalid": 0,
            "names": {
                "invalid": 0,
            },
        },
        "represented_country": {
            "invalid": 0,
            "names": {
                "invalid": 0,
            },
        },
        "unk_base": {"blah": 1},
    }

    city = geo_service.models.City(raw_invalid_data)

    country = geo_service.models.Country(raw_invalid_data)

    asn = geo_service.models.ASN(
        {
            "unk_base": {"blah": 1},
            "autonomous_system_organization": "AWESOME-02",
            "autonomous_system_number": 42,
        }
    )

    assert not hasattr(city, "unk_base")
    assert not hasattr(country, "unk_base")
    assert not hasattr(asn, "unk_base")


raw_country_data_with_locales = {
    "success": True,
    "ip_address": "1.2.3.4",
    "continent": {
        "code": "NA",
        "geoname_id": 42,
        "names": {
            "de": "Nordamerika",
            "en": "North America",
            "es": "América del Norte",
            "ja": "北アメリカ",
            "pt-BR": "América do Norte",
            "ru": "Северная Америка",
            "zh-CN": "北美洲",
        },
    },
    "country": {
        "geoname_id": 1,
        "iso_code": "US",
        "names": {
            "en": "United States of America",
            "fr": "États-Unis",
            "zh-CN": "美国",
        },
    },
}


def test_names():
    model = geo_service.models.Country(raw_country_data_with_locales, locales=["sq", "ar"])

    assert model.continent.names == raw_country_data_with_locales["continent"]["names"], (
        "Correct names dict for continent"
    )
    assert model.country.names == raw_country_data_with_locales["country"]["names"], (
        "Correct names dict for country"
    )


def test_three_locales():
    model = geo_service.models.Country(raw_country_data_with_locales, locales=["fr", "zh-CN", "en"])

    assert model.continent.name == "北美洲", "continent name is in Chinese (no French available)"
    assert model.country.name == "États-Unis", "country name is in French"


def test_two_locales():
    model = geo_service.models.Country(raw_country_data_with_locales, locales=["ak", "fr"])

    assert model.continent.name is None, "continent name is undef (no Akan or French available)"
    assert model.country.name == "États-Unis", "country name is in French"


def test_unknown_locale():
    model = geo_service.models.Country(raw_country_data_with_locales, locales=["aa"])

    assert model.continent.name is None, "continent name is undef (no Afar available)"
    assert model.country.name is None, "country name is in None (no Afar available)"


def test_german():
    model = geo_service.models.Country(raw_country_data_with_locales, locales=["de"])
    assert model.continent.name == "Nordamerika", "Correct german name for continent"
