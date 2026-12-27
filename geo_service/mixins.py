"""This package contains utility mixins"""

from typing import Any


class SimpleEquality:
    """Naive __dict__ equality mixin"""

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, self.__class__) and self.__dict__ == other.__dict__

    def __ne__(self, other: Any) -> bool:
        return not self.__eq__(other)
