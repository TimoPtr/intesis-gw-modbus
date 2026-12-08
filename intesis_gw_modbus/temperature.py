# Copyright (c) 2026 Timothy (TimoPtr)
"""Temperature register scaling for the three DIP-switch formats."""

import math
from typing import Final

from .enums import TemperatureFormat
from .errors import UnsupportedValueError

INIT_VALUE: Final = 0x8000
"""Raw value every data register holds while the gateway initialises."""

_RAW_LIMIT: Final = 0x7FFF
"""Largest magnitude a temperature register holds; 0x8000 is the sentinel."""

# Wide enough for every brand's setpoint: a Hitachi unit goes up to 32 °C,
# which its manual (v1.6) gives as 94 °F.
_CELSIUS_RANGE: Final = range(16, 33)
_FAHRENHEIT_RANGE: Final = range(60, 95)
_DECICELSIUS_RANGE: Final = range(160, 321)


def to_celsius(raw: int | None, fmt: TemperatureFormat) -> float | None:
    """Decode a temperature register into degrees Celsius."""
    if raw is None:
        return None
    if fmt is TemperatureFormat.DECICELSIUS:
        return raw / 10
    if fmt is TemperatureFormat.FAHRENHEIT:
        return round((raw - 32) * 5 / 9, 1)
    return float(raw)


def from_celsius(value: float, fmt: TemperatureFormat) -> int:
    """Encode degrees Celsius into the register value the gateway expects."""
    if not math.isfinite(value):
        raise UnsupportedValueError(f"temperature {value} is not a finite number")
    if fmt is TemperatureFormat.DECICELSIUS:
        raw = round(value * 10)
    elif fmt is TemperatureFormat.FAHRENHEIT:
        raw = round(value * 9 / 5 + 32)
    else:
        raw = round(value)
    if not -_RAW_LIMIT <= raw <= _RAW_LIMIT:
        raise UnsupportedValueError(f"temperature {value} does not fit the register")
    return raw


def detect_temperature_format(raw_setpoint: int | None) -> TemperatureFormat | None:
    """Infer the format from a raw setpoint; the three ranges do not overlap."""
    if raw_setpoint is None:
        return None
    if raw_setpoint in _CELSIUS_RANGE:
        return TemperatureFormat.CELSIUS
    if raw_setpoint in _FAHRENHEIT_RANGE:
        return TemperatureFormat.FAHRENHEIT
    if raw_setpoint in _DECICELSIUS_RANGE:
        return TemperatureFormat.DECICELSIUS
    return None


def setpoint_step(fmt: TemperatureFormat) -> float:
    """
    Return the setpoint step a user interface should offer.

    Whole-degree formats step by 1 in the gateway's own unit; the value is
    not converted for Fahrenheit because Home Assistant applies the step in
    the display unit, where 1 °F is exact. Decicelsius units accept halves.
    """
    return 0.5 if fmt is TemperatureFormat.DECICELSIUS else 1.0
