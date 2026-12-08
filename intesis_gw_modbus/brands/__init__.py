# Copyright (c) 2026 Timothy (TimoPtr)
"""Brand tables: one module per AC brand, registered here."""

from collections.abc import Mapping
from typing import Final

from .base import BrandTable
from .daikin import DAIKIN
from .hisense import HISENSE
from .hitachi import HITACHI
from .lg import LG
from .mhi import MHI
from .mitsubishi_electric import MITSUBISHI_ELECTRIC
from .panasonic import PANASONIC
from .samsung import SAMSUNG
from .toshiba import TOSHIBA

BRANDS: Final[Mapping[str, BrandTable]] = {
    brand.key: brand
    for brand in (
        MHI,
        DAIKIN,
        HITACHI,
        PANASONIC,
        TOSHIBA,
        SAMSUNG,
        HISENSE,
        MITSUBISHI_ELECTRIC,
        LG,
    )
}
"""Every brand this library has a table for, by key."""


def brand_for_device_id(device_id: int) -> BrandTable | None:
    """Return the brand whose single-unit gateway reports ``device_id``."""
    for brand in BRANDS.values():
        if brand.device_id == device_id:
            return brand
    return None


__all__ = ["BRANDS", "BrandTable", "brand_for_device_id"]
