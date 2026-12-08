# Copyright (c) 2026 Timothy (TimoPtr)
"""The Intesis gateway models this library knows."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from .brands import BRANDS, BrandTable
from .brands.daikin import DAIKIN
from .brands.hisense import HISENSE
from .brands.hitachi import HITACHI
from .brands.lg import LG
from .brands.mhi import MHI
from .brands.mitsubishi_electric import MITSUBISHI_ELECTRIC
from .brands.panasonic import PANASONIC
from .brands.samsung import SAMSUNG
from .brands.toshiba import TOSHIBA
from .enums import GatewayFamily


@dataclass(frozen=True, kw_only=True)
class GatewayModel:
    """One Intesis gateway part number."""

    name: str
    brand: BrandTable
    family: GatewayFamily
    unit_count: int | None
    """Indoor units a multi-unit gateway addresses; ``None`` for single-unit."""


MODELS: Final[Mapping[str, GatewayModel]] = {
    model.name: model
    for model in (
        GatewayModel(
            name="INMBSMHI001R000",
            brand=MHI,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSMHI048O000",
            brand=MHI,
            family=GatewayFamily.MULTI_UNIT,
            unit_count=48,
        ),
        GatewayModel(
            name="INMBSMHI128O000",
            brand=MHI,
            family=GatewayFamily.MULTI_UNIT,
            unit_count=128,
        ),
        GatewayModel(
            name="INMBSDAI001R000",
            brand=DAIKIN,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSHIT001R000",
            brand=HITACHI,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSPAN001R000",
            brand=PANASONIC,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSTOS001R000",
            brand=TOSHIBA,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSSAM001R000",
            brand=SAMSUNG,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSHIS001R000",
            brand=HISENSE,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSMIT001I000",
            brand=MITSUBISHI_ELECTRIC,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
        GatewayModel(
            name="INMBSLGE001R000",
            brand=LG,
            family=GatewayFamily.SINGLE_UNIT,
            unit_count=None,
        ),
    )
}
"""Every gateway model this library models, by part number."""

KNOWN_DEVICE_IDS: Final[Mapping[int, str]] = {
    # INMBSFGL001R000 and INMBSFGL001I000 report the same id and document
    # different registers, so the id does not say which map to read
    0x0D00: "Fujitsu",
}
"""Register 49 values of single-unit gateways documented but not tabled."""


def model_for_device_id(device_id: int) -> GatewayModel | None:
    """Return the single-unit model whose brand reports ``device_id``."""
    for model in MODELS.values():
        if (
            model.family is GatewayFamily.SINGLE_UNIT
            and model.brand.device_id == device_id
            and model.brand.key in BRANDS
        ):
            return model
    return None
