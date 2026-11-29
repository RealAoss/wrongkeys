"""wrongkeys: detect and repair text typed with the wrong keyboard layout."""

from .convert import conversions, convert
from .engine import Guess, detect, fix, is_protected
from .layouts import LAYOUTS, Layout, get_layout

__version__ = "0.1.1"

__all__ = [
    "convert",
    "conversions",
    "detect",
    "fix",
    "Guess",
    "is_protected",
    "LAYOUTS",
    "Layout",
    "get_layout",
    "__version__",
]
