"""
Models
======

"""

from typing import Any, cast

import geo_service.records
from geo_service.mixins import SimpleEquality


class Country(SimpleEquality):
    """Model for the Country web service.

    This class provides the following attributes:

    .. attribute:: continent

      Continent object for the requested IP address.

      :type: :py:class:`geo_service.records.Continent`

    .. attribute:: country

      Country object for the requested IP address. This record represents the
      country where MaxMind believes the IP is located.

      :type: :py:class:`geo_service.records.Country`

    .. attribute:: registered_country

      The registered country object for the requested IP address. This record
      represents the country where the ISP has registered a given IP block in
      and may differ from the user's country.

      :type: :py:class:`geo_service.records.Country`

    """

    continent: geo_service.records.Continent
    country: geo_service.records.Country
    registered_country: geo_service.records.Country
    ip_address: str

    def __init__(self, raw_response: dict[str, Any], locales: list[str] | None = None) -> None:
        if locales is None:
            locales = ["en"]

        self._locales = locales
        self.ip_address = cast(str, raw_response.get("ip_address"))
        self.continent = geo_service.records.Continent(locales, **raw_response.get("continent", {}))
        self.country = geo_service.records.Country(locales, **raw_response.get("country", {}))
        self.registered_country = geo_service.records.Country(
            locales, **raw_response.get("registered_country", {})
        )
        self.raw = raw_response

    def __repr__(self) -> str:
        return f"{self.__module__}.{self.__class__.__name__}({self.raw}, {self._locales})"


class City(Country):
    """Model for the City web service.

    .. attribute:: city

      City object for the requested IP address.

      :type: :py:class:`geo_service.records.City`

    .. attribute:: continent

      Continent object for the requested IP address.

      :type: :py:class:`geo_service.records.Continent`

    .. attribute:: country

      Country object for the requested IP address. This record represents the
      country where MaxMind believes the IP is located.

      :type: :py:class:`geo_service.records.Country`

    .. attribute:: location

      Location object for the requested IP address.

      :type: :py:class:`geo_service.records.Location`

    .. attribute:: postal

      Postal object for the requested IP address.

      :type: :py:class:`geo_service.records.Postal`

    .. attribute:: registered_country

      The registered country object for the requested IP address. This record
      represents the country where the ISP has registered a given IP block in
      and may differ from the user's country.

      :type: :py:class:`geo_service.records.Country`

    .. attribute:: subdivisions

      Object (tuple) representing the subdivisions of the country to which
      the location of the requested IP address belongs.

      :type: :py:class:`geo_service.records.Subdivisions`
    """

    city: geo_service.records.City
    location: geo_service.records.Location
    postal: geo_service.records.Postal
    subdivisions: geo_service.records.Subdivisions

    def __init__(self, raw_response: dict[str, Any], locales: list[str] | None = None) -> None:
        super().__init__(raw_response, locales)
        self.city = geo_service.records.City(locales, **raw_response.get("city", {}))
        self.location = geo_service.records.Location(**raw_response.get("location", {}))
        self.postal = geo_service.records.Postal(**raw_response.get("postal", {}))
        self.subdivisions = geo_service.records.Subdivisions(
            locales, *raw_response.get("subdivisions", [])
        )


class ASN(SimpleEquality):
    """Model class for the GeoLite2 ASN.

    This class provides the following attribute:
    .. attribute:: ip_address

      The IP address used in the lookup.

      :type: str

    .. attribute:: autonomous_system_number

      The autonomous system number associated with the IP address.

      :type: int

    .. attribute:: autonomous_system_organization

      The organization associated with the registered autonomous system number
      for the IP address.

      :type: str

    """

    ip_address: str
    autonomous_system_number: int | None
    autonomous_system_organization: str | None
    raw: dict[str, bool | str | int]

    def __init__(self, raw_response: dict[str, Any], locales: list[str] | None = None) -> None:
        if locales is None:
            locales = ["en"]

        self._locales = locales
        self.raw = raw_response
        self.ip_address = cast(str, raw_response.get("ip_address"))
        self.autonomous_system_number = cast(
            int | None, raw_response.get("autonomous_system_number")
        )
        self.autonomous_system_organization = cast(
            str | None, raw_response.get("autonomous_system_organization")
        )

    def __repr__(self) -> str:
        return f"{self.__module__}.{self.__class__.__name__}({self.raw})"
