"""
Errors
======

"""


class GeoIP2Error(RuntimeError):
    """There was a generic error in GeoService.

    This class represents a generic error. It extends :py:exc:`RuntimeError`
    and does not add any additional attributes.

    """


class HTTPError(GeoIP2Error):
    """There was an error when making your HTTP request.

    This class represents an HTTP transport error. It extends
    :py:exc:`GeoServiceError` and adds attributes of its own.

    :var http_status: The HTTP status code returned
    :var uri: The URI queried
    :var decoded_content: The decoded response content

    """

    def __init__(
        self,
        message: str,
        http_status: int | None = None,
        uri: str | None = None,
        decoded_content: str | None = None,
    ) -> None:
        super().__init__(message)
        self.http_status = http_status
        self.uri = uri
        self.decoded_content = decoded_content


class InvalidRequestError(GeoIP2Error):
    """The request was invalid."""
