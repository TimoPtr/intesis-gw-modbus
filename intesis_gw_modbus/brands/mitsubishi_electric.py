# Copyright (c) 2026 Timothy (TimoPtr)
"""Mitsubishi Electric domestic, Mr. Slim and City Multi lines (INMBSMIT001I000)."""

from typing import Final

from intesis_gw_modbus.enums import FanSpeed, Mode, VanePosition
from intesis_gw_modbus.registers import COMMON_REGISTERS, Register

from .base import BrandTable

# Single-unit manual r2.8 section 6, transcribed verbatim. The manual has no
# remote controller column: the four-digit value is the code itself, so it is
# given as the remote controller code too. The manual lists 1504, 5102, 6607
# and 6608 twice with different descriptions; the first entry is kept.
# Typographic apostrophes are written as plain ones.
_ERRORS: Final = {
    1102: ("1102", "Discharge Temperature high"),
    1108: ("1108", "Internal thermostat detector working (49C)"),
    1110: ("1110", "Outdoor unit fail"),
    1300: ("1300", "Pressure low"),
    1302: ("1302", "Pressure high (High pressure probe working 63H)"),
    1503: ("1503", "Protection against freeze or battery high temperature"),
    1504: ("1504", "Protection against freeze or battery high temperature"),
    1509: ("1509", "High pressure error (ball valve closed)"),
    1520: ("1520", "Super heating anomaly due to low temp. of discharge. (TH4)"),
    2500: ("2500", "Erroneous operation of drain pump"),
    2502: ("2502", "Erroneous operation of drain pump"),
    2503: ("2503", "Drain sensor anomaly (DS)"),
    4030: ("4030", "Serial transmission error"),
    4100: ("4100", "Compressor pause due to excess of current (initial block)"),
    4101: ("4101", "Compressor pause due to excess of current (overload)"),
    4102: ("4102", "Phase detection opened"),
    4103: ("4103", "Anti-phase detection"),
    4108: ("4108", "Phase opened in phase L2 or connector 51CM opened"),
    4118: ("4118", "Error in the anti-phase detector (electronic board)"),
    4124: ("4124", "Connector 49L opened"),
    4210: ("4210", "Cut due to over-current of compressor"),
    4220: ("4220", "Voltage anomaly"),
    4230: ("4230", "Radiator panel temperature anomaly (TH8)"),
    5101: ("5101", "Ambient temperature probe anomaly (TH1), indoor unit"),
    5102: ("5102", "Liquid probe anomaly (TH2)"),
    5104: ("5104", "Error detection in discharge temperature"),
    5105: ("5105", "Outdoor probe error TH3"),
    5106: ("5106", "Outdoor probe errorTH7"),
    5107: ("5107", "Outdoor probe errorTH6"),
    5110: ("5110", "Outdoor probe errorTH8"),
    5202: ("5202", "Connector 63L opened"),
    5300: ("5300", "Current probe error"),
    6600: ("6600", "MNET duplicated address definition"),
    6602: ("6602", "MNET Line transmission hardware error"),
    6603: ("6603", "MNET BUS busy"),
    6606: ("6606", "MNET Line transmission error"),
    6607: ("6607", "MNET transmission error"),
    6608: ("6608", "MNET transmission error"),
    6831: ("6831", "AC's remote command transmission error (reception error)"),
    6832: ("6832", "AC's remote command transmission error (transmission error)"),
    6840: ("6840", "Transmission error with the indoor/outdoor unit (reception error)"),
    6841: (
        "6841",
        "Transmission error with the indoor/outdoor unit (transmission error)",
    ),
    6844: (
        "6844",
        (
            "Error in inter-connection cable in the indoor/outdoor unit, indoor "
            "unit number deactivated (5 min or more)"
        ),
    ),
    6845: (
        "6845",
        (
            "Error in inter-connection cable in the indoor/outdoor unit (cabling "
            "error, disconnection)"
        ),
    ),
    6846: ("6846", "Initial timer deactivated"),
}

MITSUBISHI_ELECTRIC: Final = BrandTable(
    key="mitsubishi_electric",
    name="Mitsubishi Electric",
    device_id=0x0500,
    modes={
        0: Mode.AUTO,
        1: Mode.HEAT,
        2: Mode.DRY,
        3: Mode.FAN,
        4: Mode.COOL,
    },
    # "Low", "Mid-1", "Mid-2" and "High" in the manual
    fan_speeds={
        0: FanSpeed.AUTO,
        1: FanSpeed.LOW,
        2: FanSpeed.MEDIUM_1,
        3: FanSpeed.MEDIUM_2,
        4: FanSpeed.HIGH,
    },
    # 1 is "Horizontal" and 5 "Vertical" in the manual
    vane_positions={
        0: VanePosition.AUTO,
        1: VanePosition.POSITION_1,
        2: VanePosition.POSITION_2,
        3: VanePosition.POSITION_3,
        4: VanePosition.POSITION_4,
        5: VanePosition.POSITION_5,
        10: VanePosition.SWING,
    },
    # Section 3.2. The gateway has no switch value register (48).
    registers=COMMON_REGISTERS
    | {
        Register.BLOCK_PERIODIC_SENDINGS,
    },
    # Register 4: 16..32 °C. The gateway has no setpoint limit registers.
    setpoint_min=16.0,
    setpoint_max=32.0,
    errors=_ERRORS,
)
