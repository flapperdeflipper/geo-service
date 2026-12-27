"""

Records
=======

"""

from abc import ABCMeta
from typing import Any

from geo_service.mixins import SimpleEquality


class Record(SimpleEquality, metaclass=ABCMeta):
    """All records are subclasses of the abstract class ``Record``."""

    def __repr__(self) -> str:
        args = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())

        return f"{self.__module__}.{self.__class__.__name__}({args})"


class PlaceRecord(Record, metaclass=ABCMeta):
    """All records with :py:attr:`names` subclass :py:class:`PlaceRecord`."""

    names: dict[str, str]
    _locales: list[str]

    def __init__(
        self,
        locales: list[str] | None = None,
        names: dict[str, str] | None = None,
    ) -> None:
        if locales is None:
            locales = ["en"]
        self._locales = locales

        if names is None:
            names = {}
        self.names = names

    @property
    def name(self) -> str | None:
        """Dict with locale codes as keys and localized name as value."""

        return next((self.names.get(x) for x in self._locales if x in self.names), None)


class City(PlaceRecord):
    """Contains data for the city record associated with an IP address.

    This class contains the city-level data associated with an IP address.

    This record is returned by ``city``.

    Attributes:

    .. attribute:: geoname_id

      The GeoName ID for the city.

      :type: int

    .. attribute:: name

      The name of the city based on the locales list passed to the
      constructor.

      :type: str

    .. attribute:: names

      A dictionary where the keys are locale codes
      and the values are names.

      :type: dict

    """

    geoname_id: int | None

    def __init__(
        self,
        locales: list[str] | None = None,
        geoname_id: int | None = None,
        names: dict[str, str] | None = None,
        **_: Any,
    ) -> None:
        self.geoname_id = geoname_id
        super().__init__(locales, names)


class Continent(PlaceRecord):
    """Contains data for the continent record associated with an IP address.

    This class contains the continent-level data associated with an IP
    address.

    Attributes:
    .. attribute:: code

      A two character continent code like "NA" (North America)
      or "OC" (Oceania).

      :type: str

    .. attribute:: geoname_id

      The GeoName ID for the continent.

      :type: int

    .. attribute:: name

      Returns the name of the continent based on the locales list passed to
      the constructor.

      :type: str

    .. attribute:: names

      A dictionary where the keys are locale codes
      and the values are names.

      :type: dict

    """

    code: str | None
    geoname_id: int | None

    def __init__(
        self,
        locales: list[str] | None = None,
        code: str | None = None,
        geoname_id: int | None = None,
        names: dict[str, str] | None = None,
        **_: Any,
    ) -> None:
        self.code = code
        self.geoname_id = geoname_id
        super().__init__(locales, names)


class Country(PlaceRecord):
    """Contains data for the country record associated with an IP address.

    This class contains the country-level data associated with an IP address.

    Attributes:
    .. attribute:: geoname_id

      The GeoName ID for the country.

      :type: int

    .. attribute:: is_in_european_union

      This is true if the country is a member state of the European Union.

      :type: bool

    .. attribute:: iso_code

      The two-character `ISO 3166-1
      <https://en.wikipedia.org/wiki/ISO_3166-1>`_ alpha code for the
      country.

      :type: str

    .. attribute:: name

      The name of the country based on the locales list passed to the
      constructor.

      :type: str

    .. attribute:: names

      A dictionary where the keys are locale codes and the values
      are names.

      :type: dict

    """

    geoname_id: int | None
    is_in_european_union: bool
    iso_code: str | None

    def __init__(
        self,
        locales: list[str] | None = None,
        geoname_id: int | None = None,
        is_in_european_union: bool = False,
        iso_code: str | None = None,
        names: dict[str, str] | None = None,
        **_: Any,
    ) -> None:
        self.geoname_id = geoname_id
        self.is_in_european_union = is_in_european_union
        self.iso_code = iso_code
        super().__init__(locales, names)


class Location(Record):
    """Contains data for the location record associated with an IP address.

    This class contains the location data associated with an IP address.

    This record is returned by ``city``.

    Attributes:
    .. attribute:: accuracy_radius

      The approximate accuracy radius in kilometers around the latitude and
      longitude for the IP address. This is the radius where we have a 67%
      confidence that the device using the IP address resides within the
      circle centered at the latitude and longitude with the provided radius.

      :type: int

    .. attribute:: latitude

      The approximate latitude of the location associated with the IP
      address. This value is not precise and should not be used to identify a
      particular address or household.

      :type: float

    .. attribute:: longitude

      The approximate longitude of the location associated with the IP
      address. This value is not precise and should not be used to identify a
      particular address or household.

      :type: float

    .. attribute:: time_zone

      The time zone associated with location, as specified by the `IANA Time
      Zone Database <https://www.iana.org/time-zones>`_, e.g.,
      "America/New_York".

      :type: str

    """

    accuracy_radius: int | None
    latitude: float | None
    longitude: float | None
    time_zone: str | None

    def __init__(
        self,
        accuracy_radius: int | None = None,
        latitude: float | None = None,
        longitude: float | None = None,
        time_zone: str | None = None,
        **_: Any,
    ) -> None:
        self.accuracy_radius = accuracy_radius
        self.latitude = latitude
        self.longitude = longitude
        self.time_zone = time_zone


class Postal(Record):
    """Contains data for the postal record associated with an IP address.

    This class contains the postal data associated with an IP address.

    This attribute is returned by ``city``.

    Attributes:

    .. attribute:: code

      The postal code of the location. Postal
      codes are not available for all countries. In some countries, this will
      only contain part of the postal code.

      :type: str
    """

    code: str | None

    def __init__(self, code: str | None = None, **_: Any) -> None:
        self.code = code


class Subdivision(PlaceRecord):
    """Contains data for the subdivisions associated with an IP address.

    This class contains the subdivision data associated with an IP address.

    This attribute is returned by ``city``.

    Attributes:

    .. attribute:: geoname_id

      This is a GeoName ID for the subdivision.

      :type: int

    .. attribute:: iso_code

      This is a string up to three characters long
      contain the subdivision portion of the `ISO 3166-2 code
      <https://en.wikipedia.org/wiki/ISO_3166-2>`_.

      :type: str

    .. attribute:: name

      The name of the subdivision based on the locales list passed to the
      constructor.

      :type: str

    .. attribute:: names

      A dictionary where the keys are locale codes and the
      values are names

      :type: dict

    """

    geoname_id: int | None
    iso_code: str | None

    def __init__(
        self,
        locales: list[str] | None = None,
        geoname_id: int | None = None,
        iso_code: str | None = None,
        names: dict[str, str] | None = None,
        **_: Any,
    ) -> None:
        self.geoname_id = geoname_id
        self.iso_code = iso_code
        super().__init__(locales, names)


class Subdivisions(tuple[Subdivision, ...]):
    """A tuple-like collection of subdivisions associated with an IP address.

    This class contains the subdivisions of the country associated with the
    IP address from largest to smallest.

    For instance, the response for Oxford in the United Kingdom would have
    England as the first element and Oxfordshire as the second element.

    This attribute is returned by ``city``.
    """

    def __new__(cls, locales: list[str] | None, *subdivisions: dict[str, Any]) -> "Subdivisions":
        return super().__new__(cls, (Subdivision(locales, **x) for x in subdivisions))

    def __init__(
        self,
        locales: list[str] | None,
        *subdivisions: dict[str, Any],
    ) -> None:
        self._locales = locales
        super().__init__()

    @property
    def most_specific(self) -> Subdivision:
        """The most specific (smallest) subdivision available.

        If there are no :py:class:`Subdivision` objects for the response,
        this returns an empty :py:class:`Subdivision`.

        :type: :py:class:`Subdivision`
        """
        try:
            return self[-1]
        except IndexError:
            return Subdivision(self._locales)
