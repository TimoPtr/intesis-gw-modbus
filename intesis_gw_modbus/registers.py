# Copyright (c) 2026 Timothy (TimoPtr)
"""The registers of the single-unit gateways (INMBSxxx001R000), by name."""

from enum import IntEnum, unique
from typing import Final


@unique
class Register(IntEnum):
    """
    A register of a single-unit gateway; the value is its protocol address.

    The single-unit manuals give a register the same meaning wherever they
    document its address. They do not document the same addresses: each
    brand's table lists the ones its manual has. The comments quote the title
    the manuals give the register.

    The register tables of the single-unit manuals found on the HMS site were
    compared title by title in December 2026 (MHI, Daikin, Hitachi, Panasonic,
    Toshiba, LG, Samsung, Fujitsu, Hisense, Midea, Mitsubishi Electric): none
    gives an address two meanings, though some differ in which registers can
    be written. Not every register named here is read by the library.

    An address has one name. A brand whose manual gives a documented address
    another meaning cannot be expressed by adding a member, which is why the
    enum is ``unique``: such a brand needs its own register map.
    """

    POWER = 0  # AC unit On/Off
    MODE = 1  # AC unit Mode
    FAN_SPEED = 2  # AC unit Fan Speed
    VANE = 3  # AC unit Vane Position (Up/Down Vane Position on Daikin)
    SETPOINT = 4  # AC unit Temperature Setpoint
    AMBIENT_TEMPERATURE = 5  # AC unit Temperature reference
    WINDOW_CONTACT = 6  # Window Contact
    GATEWAY_DISABLED = 7  # INMBSxxx001R000 Disablement
    REMOTE_CONTROL_DISABLED = 8  # AC Remote Control Disablement
    OPERATION_HOURS = 9  # AC unit Operation Time
    ALARM = 10  # AC unit Alarm Status
    ERROR_CODE = 11  # Error Code
    WINDOW_TIMEOUT = 13  # "Open Window" switch-off timeout
    BAUDRATE = 14  # Modbus RTU baud-rate
    SLAVE_ADDRESS = 15  # Modbus Slave Address
    MAX_FAN_SPEEDS = 21  # Max number of fan speeds
    # Indoor unit's ambient temperature from external sensor (at Modbus side)
    EXTERNAL_TEMPERATURE = 22
    REAL_SETPOINT = 23  # AC Real temperature setpoint
    SETPOINT_MAX = 24  # Current AC max setpoint
    SETPOINT_MIN = 25  # Current AC min setpoint
    VANE_LEFT_RIGHT = 26  # AC unit Left/Right Vane Position
    VANE_UP_DOWN_PULSE = 27  # Up/Down Vane Pulse
    WINDOW_OPEN = 31  # Status (feedback) of the window contact
    VANE_LEFT_RIGHT_PULSE = 34  # Left/Right Vane pulse
    EXTERNAL_ON_OFF_DISABLED = 36  # External On/Off disablement
    AUTO_MODE = 37  # Auto Mode
    WINDOW_CONTACT_DISABLING = 40  # Window contact ON/OFF Disablement
    FILTER_RESET = 43  # Filter reset
    FILTER_STATUS = 44  # Filter status
    ERROR_RESET = 45  # Error reset
    CONTROL_LOCK = 46  # Center/Remote
    SWITCH_VALUE = 48  # Switch value
    DEVICE_ID = 49  # Device ID
    SOFTWARE_VERSION = 50  # Software version
    COMPRESSOR_STATUS = 53  # Compressor Status
    COMPRESSOR_ON_TIME = 54  # Compressor on Time
    UNDERVOLTAGE_HOURS = 55  # Under voltage counter
    ANTIFREEZE = 56  # Antifreeze operation
    OUTDOOR_INTAKE_TEMPERATURE = 60  # Outdoor Intake temperature
    ECONOMY = 64  # Economy
    INPUT_REFERENCE_TEMPERATURE = 65  # Input reference temperature
    RETURN_PATH_TEMPERATURE = 66  # Return Path temperature
    INDOOR_UNIT_COUNT = 67  # Number of Indoor Units connected
    ERROR_ADDRESS = 81  # Error address
    OUTDOOR_DEMAND_RATE = 82  # Outdoor Demand Rate DV
    OUTDOOR_DEMAND_RATE_MAX = 83  # Outdoor Demand Rate Max Value
    OUTDOOR_DEMAND_RATE_MIN = 84  # Outdoor Demand Rate Min Value
    BLOCK_PERIODIC_SENDINGS = 97  # Block Periodic Sendings
    MASTER = 98  # Master/Slave (gateway)
    GATEWAY_RESET = 99  # Reset


COMMON_REGISTERS: Final[frozenset[Register]] = frozenset(
    {
        Register.POWER,
        Register.MODE,
        Register.FAN_SPEED,
        Register.VANE,
        Register.SETPOINT,
        Register.AMBIENT_TEMPERATURE,
        Register.WINDOW_CONTACT,
        Register.GATEWAY_DISABLED,
        Register.REMOTE_CONTROL_DISABLED,
        Register.OPERATION_HOURS,
        Register.ALARM,
        Register.ERROR_CODE,
        Register.WINDOW_TIMEOUT,
        Register.BAUDRATE,
        Register.SLAVE_ADDRESS,
        Register.MAX_FAN_SPEEDS,
        Register.EXTERNAL_TEMPERATURE,
        Register.REAL_SETPOINT,
        Register.DEVICE_ID,
        Register.SOFTWARE_VERSION,
    }
)
"""The registers the manual of every supported brand documents."""
