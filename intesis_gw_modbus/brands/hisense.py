# Copyright (c) 2026 Timothy (TimoPtr)
"""Hisense VRF line (INMBSHIS001R000)."""

from typing import Final

from intesis_gw_modbus.enums import FanSpeed, Mode, VanePosition
from intesis_gw_modbus.registers import COMMON_REGISTERS, Register

from .base import BrandTable

# Single-unit manual v1.6 section 6, transcribed verbatim. The remote
# controller shows the code in hexadecimal. The manual lists codes 4 and 6
# twice, the second time as "04." and "06."; the first entry is kept.
_ERRORS: Final = {
    1: ("01", "Tripping of Protection Device"),
    2: ("02", "Tripping of Protection Device"),
    3: ("03", "Abnormality between Indoor and Outdoor"),
    4: ("04", "Abnormality between Inverter and Control PCB"),
    5: ("05", "Abnormality of Power Source Wiring"),
    6: ("06", "Fan motor locked, overload, over current"),
    7: ("07", "Overcurrent of AC input"),
    8: ("08", "Electronic expansion valve drive error"),
    9: ("09", "Heater overheat"),
    17: ("11", "Dust collector error / No-maintenance filter error"),
    18: ("12", "Capacity setting error (indoor)"),
    19: ("13", "Shortage of water supply"),
    20: ("14", "Malfunctions of a humidifier system (water leaking)"),
    25: ("19", "Malfunctions in a sensor system"),
    33: ("21", "Sensor system of drain water error"),
    34: ("22", "Heat exchanger (1) (Liquid pipe) thermistor system error"),
    35: ("23", "Heat exchanger (1) (Gas pipe) thermistor system error"),
    36: ("24", "Sensor system error of fan motor locked, overload"),
    41: ("29", "Sensor system of swing flag motor error"),
    48: ("30", "Sensor system of over-current of AC input"),
    49: ("31", "Suction air thermistor error"),
    50: ("32", "Discharge air thermistor system error"),
    53: ("35", "Contamination sensor error"),
    54: ("36", "Humidity sensor error"),
    56: ("38", "Remote control thermistor error"),
    57: ("39", "Radiation sensor error"),
    67: ("43", "High pressure switch sensor"),
    68: ("44", "Protection devices activated"),
    69: ("45", "Outdoor unit PCB assembly failure"),
    70: ("46", "High pressure switch (HPS) activated"),
    71: ("47", "Low pressure switch (LPS) activated"),
    81: ("51", "Overload of inverter compressor motor"),
    82: ("52", "Over current of STD compressor motor"),
    83: ("53", "Overload of fan motor / Over current of fan motor"),
    84: ("54", "Over current of AC input"),
    86: ("56", "Electronic expansion valve drive error"),
    87: ("57", "Four-way valve error"),
    88: ("58", "Pump motor over current"),
    176: ("b0", "Incorrect setting address or refrigerant cycle"),
    177: ("b1", "Incorrect setting address or refrigerant cycle"),
    181: ("b5", "Incorrect setting of indoor unit number for H-LINK type"),
    238: ("EE", "Water temperature abnormal"),
}

HISENSE: Final = BrandTable(
    key="hisense",
    name="Hisense",
    device_id=0x2B00,
    modes={
        0: Mode.AUTO,
        1: Mode.HEAT,
        2: Mode.DRY,
        3: Mode.FAN,
        4: Mode.COOL,
    },
    # 4 is "Super-high" in the manual
    fan_speeds={
        0: FanSpeed.AUTO,
        1: FanSpeed.LOW,
        2: FanSpeed.MEDIUM,
        3: FanSpeed.HIGH,
        4: FanSpeed.POWERFUL,
    },
    vane_positions={
        1: VanePosition.POSITION_1,
        2: VanePosition.POSITION_2,
        3: VanePosition.POSITION_3,
        4: VanePosition.POSITION_4,
        5: VanePosition.POSITION_5,
        6: VanePosition.POSITION_6,
        7: VanePosition.POSITION_7,
        10: VanePosition.SWING,
    },
    # Sections 3.2.1 and 3.2.2: the same addresses as a Hitachi gateway.
    # Register 34 (left/right vane pulse) is not modelled.
    registers=COMMON_REGISTERS
    | {
        Register.SETPOINT_MAX,
        Register.SETPOINT_MIN,
        Register.WINDOW_OPEN,
        Register.VANE_LEFT_RIGHT_PULSE,
        Register.ERROR_RESET,
        Register.SWITCH_VALUE,
        Register.RETURN_PATH_TEMPERATURE,
        Register.ERROR_ADDRESS,
        Register.MASTER,
        Register.GATEWAY_RESET,
    },
    # Register 4: 16..32 °C, until registers 24 and 25 report the unit's own.
    setpoint_min=16.0,
    setpoint_max=32.0,
    errors=_ERRORS,
)
