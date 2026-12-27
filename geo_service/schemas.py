"""JSON schemas of the responses of geo-service."""

CITY_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "success": {"type": "boolean"},
        "ip_address": {"type": "string"},
        "city": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "names"],
        },
        "continent": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "code": {"type": "string"},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "code", "names"],
        },
        "country": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "iso_code": {"type": "string"},
                "is_in_european_union": {"type": "integer"},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "iso_code", "is_in_european_union", "names"],
        },
        "registered_country": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "iso_code": {"type": "string"},
                "is_in_european_union": {"type": "integer"},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "iso_code", "is_in_european_union", "names"],
        },
        "location": {
            "type": "object",
            "properties": {
                "accuracy_radius": {"type": ["null", "integer"]},
                "time_zone": {"type": "string"},
                "latitude": {"type": ["null", "number"]},
                "longitude": {"type": ["null", "number"]},
            },
            "additionalProperties": False,
            "required": ["accuracy_radius", "time_zone", "latitude", "longitude"],
        },
        "postal": {
            "type": "object",
            "properties": {
                "code": {"type": "string"},
            },
            "additionalProperties": False,
            "required": ["code"],
        },
        "subdivisions": {
            "type": "array",
            "uniqueItems": True,
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["geoname_id", "iso_code", "names"],
                "properties": {
                    "geoname_id": {"type": ["null", "integer"]},
                    "iso_code": {"type": "string"},
                    "names": {
                        "type": "object",
                        "properties": {
                            "de": {"type": "string"},
                            "en": {"type": "string"},
                            "es": {"type": "string"},
                            "fr": {"type": "string"},
                            "ja": {"type": "string"},
                            "pt-BR": {"type": "string"},
                            "ru": {"type": "string"},
                            "zh-CN": {"type": "string"},
                        },
                    },
                },
            },
        },
    },
    "required": [
        "success",
        "ip_address",
        "city",
        "continent",
        "country",
        "registered_country",
        "location",
        "postal",
        "subdivisions",
    ],
}


ASN_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "success": {"type": "boolean"},
        "ip_address": {"type": "string"},
        "autonomous_system_number": {"type": ["null", "integer"]},
        "autonomous_system_organization": {"type": "string"},
    },
    "required": [
        "success",
        "ip_address",
        "autonomous_system_number",
        "autonomous_system_organization",
    ],
}


COUNTRY_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "success": {"type": "boolean"},
        "ip_address": {"type": "string"},
        "continent": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "code": {"type": "string"},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "code", "names"],
        },
        "country": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "iso_code": {"type": "string"},
                "is_in_european_union": {"type": "integer"},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "iso_code", "is_in_european_union", "names"],
        },
        "registered_country": {
            "type": "object",
            "properties": {
                "geoname_id": {"type": ["null", "integer"]},
                "iso_code": {"type": "string"},
                "is_in_european_union": {"type": "integer"},
                "names": {
                    "type": "object",
                    "properties": {
                        "de": {"type": "string"},
                        "en": {"type": "string"},
                        "es": {"type": "string"},
                        "fr": {"type": "string"},
                        "ja": {"type": "string"},
                        "pt-BR": {"type": "string"},
                        "ru": {"type": "string"},
                        "zh-CN": {"type": "string"},
                    },
                },
            },
            "additionalProperties": False,
            "required": ["geoname_id", "iso_code", "is_in_european_union", "names"],
        },
    },
    "required": ["success", "ip_address", "continent", "country", "registered_country"],
}
