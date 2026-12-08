# Copyright (c) 2026 Timothy (TimoPtr)
"""Enumerations shared by every Intesis gateway family."""

from enum import StrEnum


class TemperatureFormat(StrEnum):
    """How the gateway's DIP switches scale temperature registers."""

    CELSIUS = "celsius"
    DECICELSIUS = "decicelsius"
    FAHRENHEIT = "fahrenheit"


class GatewayFamily(StrEnum):
    """The two Intesis INMBS gateway families."""

    SINGLE_UNIT = "single_unit"
    MULTI_UNIT = "multi_unit"


class Mode(StrEnum):
    """Air conditioner operating mode."""

    AUTO = "auto"
    HEAT = "heat"
    DRY = "dry"
    FAN = "fan"
    COOL = "cool"


class FanSpeed(StrEnum):
    """Air conditioner fan speed."""

    AUTO = "auto"
    LOW = "low"
    MEDIUM = "medium"
    MEDIUM_1 = "medium_1"
    MEDIUM_2 = "medium_2"
    HIGH = "high"
    POWERFUL = "powerful"
    SPEED_1 = "speed_1"
    SPEED_2 = "speed_2"
    SPEED_3 = "speed_3"
    SPEED_4 = "speed_4"
    SPEED_5 = "speed_5"
    SPEED_6 = "speed_6"
    SPEED_7 = "speed_7"


class VanePosition(StrEnum):
    """Air conditioner vane (louver) position."""

    AUTO = "auto"
    NO_SWING = "no_swing"
    SWING = "swing"
    SWIRL = "swirl"
    POSITION_1 = "position_1"
    POSITION_2 = "position_2"
    POSITION_3 = "position_3"
    POSITION_4 = "position_4"
    POSITION_5 = "position_5"
    POSITION_6 = "position_6"
    POSITION_7 = "position_7"


class ControlLock(StrEnum):
    """Single-unit gateway Center/Remote lock state (register 46)."""

    REMOTE_UNLOCK = "remote_unlock"
    LOCK_ON_OFF = "lock_on_off"
    LOCK_ALL = "lock_all"
    REMOTE_ONLY = "remote_only"


class ErrorState(StrEnum):
    """Brand-independent summary of the error code register."""

    NONE = "none"
    INITIALISING = "initialising"
    COMMUNICATION_ERROR = "communication_error"
    UNIT_ERROR = "unit_error"


class Feature(StrEnum):
    """
    What a single-unit gateway has only if its brand documents the register.

    Everything else a single-unit gateway offers is common to every brand.
    """

    SETPOINT_LIMITS = "setpoint_limits"
    WINDOW_STATUS = "window_status"
    CONTROL_LOCK = "control_lock"
    UNDERVOLTAGE_HOURS = "undervoltage_hours"
    OUTDOOR_INTAKE_TEMPERATURE = "outdoor_intake_temperature"
    INPUT_REFERENCE_TEMPERATURE = "input_reference_temperature"
    RETURN_PATH_TEMPERATURE = "return_path_temperature"
    BLOCK_PERIODIC_SENDINGS = "block_periodic_sendings"
    BUS_MASTER = "bus_master"
    ERROR_ADDRESS = "error_address"
    ERROR_RESET = "error_reset"
    GATEWAY_RESET = "gateway_reset"
