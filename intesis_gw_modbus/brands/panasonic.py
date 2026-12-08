# Copyright (c) 2026 Timothy (TimoPtr)
"""Panasonic ECOi, ECOg and PACi lines (INMBSPAN001R000)."""

from typing import Final

from intesis_gw_modbus.enums import FanSpeed, Mode, VanePosition
from intesis_gw_modbus.registers import COMMON_REGISTERS, Register

from .base import BrandTable

# Single-unit manual v2.8 section 7, transcribed verbatim. The manual prints
# the value of register 11 in hexadecimal ("0A" is A10, "FC" is P29); the keys
# here are the same values in decimal. The remote controller code is the
# manual's "Error in RC" column. The manual prints P29 at 252 and P30 at 253,
# one below where the other codes of the group put them; kept as printed.
_ERRORS: Final = {
    1: ("A01", "GHP - Engine oil pressure fault"),
    2: ("A02", "GHP - Engine oil level fault"),
    3: ("A03", "GHP - Engine over speed"),
    4: ("A04", "GHP - Engine under speed"),
    5: ("A05", "GHP - Ignition power supply failure"),
    6: ("A06", "GHP - Engine start up failure"),
    7: ("A07", "GHP - Fuel gas valve failure"),
    8: ("A08", "GHP - Engine stalled"),
    9: ("A09", "GHP - Engine overload"),
    10: ("A10", "GHP - High exhaust gas temp"),
    11: ("A11", "GHP - Engine oil level failure"),
    12: ("A12", "GHP - Throttle actuator fault"),
    13: ("A13", "GHP - Fuel gas valve adjustment failure"),
    14: ("A14", "GHP - Engine oil pressure sensor fault"),
    15: ("A15", "GHP - Starter power output short circuit"),
    16: ("A16", "GHP - Starter motor locked"),
    17: ("A17", "GHP - Starter current (CT) coil failed"),
    19: ("A19", "GHP - Wax Valve (3 Way) fault"),
    20: ("A20", "GHP - Cooling water temp high"),
    21: ("A21", "GHP - Cooling water level fault"),
    22: ("A22", "GHP - Cooling water pump fault"),
    23: ("A23", "GHP - Engine crank angle sensor failure"),
    24: ("A24", "GHP - Engine cam angle sensor failure"),
    25: ("A25", "GHP - Clutch fault"),
    26: ("A26", "GHP - Misfire"),
    27: ("A27", "GHP - Catalyst temperature fault"),
    28: ("A28", "GHP - Generator fault"),
    29: ("A29", "GHP - Converter fault"),
    30: ("A30", "GHP - Fuel gas pressure low"),
    33: ("C01", "Duplicated setting of control address"),
    34: ("C02", "Central control number of units mis-matched"),
    35: ("C03", "Incorrect wiring of central control"),
    36: ("C04", "Incorrect connection of central control"),
    37: (
        "C05",
        (
            "System Controller fault, error in transmitting comms signal, i/door "
            "or o/door unit not working, wiring fault"
        ),
    ),
    38: (
        "C06",
        (
            "System Controller fault, error in receiving comms signal, i/door or "
            "o/door unit not working, wiring fault, CN1 not connected correctly"
        ),
    ),
    44: ("C12", "Batch alarm by local controller"),
    48: ("C16", "Transmission error from adaptor to unit"),
    49: ("C17", "Reception error to adaptor from unit"),
    50: ("C18", "Duplicate central address in adaptor"),
    51: ("C19", "Duplicate adaptor address"),
    52: ("C20", "Mix of PAC & GHP type units on adaptor"),
    53: ("C21", "Memory fault in adaptor"),
    54: ("C22", "Incorrect address setting in adaptor"),
    55: ("C23", "Host terminal software failure"),
    56: ("C24", "Host terminal hardware failure"),
    57: ("C25", "Host terminal processing failure"),
    58: ("C26", "Host terminal communication failure"),
    60: ("C28", "Reception error of S-DDC from host terminal"),
    61: ("C29", "Initialization failure of S-DDC"),
    63: ("C31", "Configuration change detected by adaptor"),
    65: (
        "E01",
        (
            "Remote control detecting error from indoor unit, Address not "
            "set/Auto address failed. Check interconnecting wiring etc. "
            "Re-address system."
        ),
    ),
    66: ("E02", "Remote detecting error from indoor unit,"),
    67: ("E03", "Indoor unit detecting error from remote,"),
    68: (
        "E04",
        (
            "Indoor seeing error from outdoor. Qty of i/d units connected are "
            "less than qty set. Check; all i/d units are ON, reset turn off all "
            "units wait 5min power up"
        ),
    ),
    69: (
        "E05",
        "Indoor unit detecting error from outdoor unit, Error in sending comms signal",
    ),
    70: (
        "E06",
        (
            "Outdoor unit detecting error from indoor unit, Error in receiving "
            "comms signal"
        ),
    ),
    71: (
        "E07",
        "Outdoor unit detecting error from indoor unit, Error in sending comms signal",
    ),
    72: ("E08", "Incorrect setting indoor/controller, Indoor address duplicated"),
    73: (
        "E09",
        (
            "Incorrect setting indoor/controller, Remote address duplicated or IR "
            "wireless controller not disabled"
        ),
    ),
    74: (
        "E10",
        "Indoor unit detecting error from 'option' plug, Error in sending comms signal",
    ),
    75: (
        "E11",
        (
            "Indoor unit detecting error from 'option' plug, Error in receiving "
            "comms signal"
        ),
    ),
    76: (
        "E12",
        (
            "Auto addressing failed, Auto address connector CN100 shorted during "
            "auto addressing"
        ),
    ),
    77: ("E13", "Indoor unit failed to send signal to remote controller"),
    78: ("E14", "Setting Failure, Duplication of master indoor units"),
    79: (
        "E15",
        (
            "Auto addressing failed, Number of indoor units connected are less "
            "than number set"
        ),
    ),
    80: (
        "E16",
        (
            "Auto addressing failed, Number of indoor units connected are more "
            "than number set"
        ),
    ),
    81: (
        "E17",
        (
            "Group control wiring error, Main indoor unit not sending signal for "
            "sub indoor units"
        ),
    ),
    82: (
        "E18",
        (
            "Group control wiring error, Main indoor unit not receiving signal "
            "for sub indoor units"
        ),
    ),
    84: ("E20", "Auto addressing failed, No indoor units connected"),
    88: ("E24", "Auto addressing failed, Error on sub outdoor unit"),
    89: ("E25", "Auto addressing failed, Error on outdoor unit address setting"),
    90: (
        "E26",
        (
            "Auto addressing failed, Quantity of main and sub outdoor units do "
            "not correspond to the number set on main outdoor unit P.C.B."
        ),
    ),
    93: (
        "E29",
        (
            "Auto addressing failed, Sub outdoor unit not receiving comms for "
            "main outdoor unit"
        ),
    ),
    95: (
        "E31",
        (
            "Between units, Comms failure with MDC, does E31 remain after power "
            "is re-instated? If so replace PCB. & power PCB"
        ),
    ),
    97: ("F01", "Indoor Heat Exch inlet temp sensor failure (E1)"),
    98: ("F02", "Indoor Heat Exch freeze temp sensor failure (E2)"),
    99: ("F03", "Indoor Heat Exch outlet temp sensor failure (E3)"),
    100: ("F04", "Outdoor Discharge temp sensor failure (TD) or (DISCH1)"),
    101: ("F05", "Outdoor Discharge temp sensor failure (DISCH2)"),
    102: ("F06", "Outdoor Heat Exch temp sensor failure (C1) or (EXG1)"),
    103: ("F07", "Outdoor Heat Exch temp sensor failure (C2) or (EXL1)"),
    104: ("F08", "Outdoor Air temp sensor failure (TO)"),
    106: ("F10", "Indoor inlet temp sensor failure"),
    107: ("F11", "Indoor outlet temp sensor failure"),
    108: ("F12", "Outdoor Intake sensor failure (TS)"),
    109: ("F13", "GHP - Cooling water temperature sensor failure"),
    112: ("F16", "Outdoor High pressure sensor failure"),
    113: ("F17", "GHP - Cooling water temperature sensor fault"),
    114: ("F18", "GHP - Exhaust gas temperature sensor fault"),
    116: ("F20", "GHP Clutch coil temperature fault"),
    119: ("F23", "Outdoor Heat Exch temp sensor failure (EXG2)"),
    120: ("F24", "Outdoor Heat Exch temp sensor failure (EXL2)"),
    125: ("F29", "Indoor EEPROM error"),
    126: ("F30", "Clock Function (RTC) fault"),
    127: ("F31", "Outdoor EEPROM error"),
    129: ("H01", "Compressor Fault, Over current (Comp1)"),
    130: ("H02", "Compressor Fault, Locked rota current detected (Comp1)"),
    131: ("H03", "Compressor Fault, No current detected (Comp1)"),
    133: ("H05", "Compressor Fault, Discharge temp not detected (Comp1)"),
    134: ("H06", "Compressor Fault, Low Pressure trip"),
    135: ("H07", "Compressor Fault, Low oil level"),
    136: ("H08", "Compressor Fault, Oil sensor Fault (Comp1)"),
    139: ("H11", "Compressor Fault, Over current (Comp2)"),
    140: ("H12", "Compressor Fault, Locked rota current detected (Comp2)"),
    141: ("H13", "Compressor Fault, No current detected (Comp2)"),
    143: ("H15", "Compressor Fault, Discharge temp not detected (Comp2)"),
    149: ("H21", "Compressor Fault, Over current (Comp3)"),
    150: ("H22", "Compressor Fault, Locked rota current detected (Comp3)"),
    151: ("H23", "Compressor Fault, No current detected (Comp3)"),
    153: ("H25", "Compressor Fault, Discharge temp not detected (Comp3)"),
    155: ("H27", "Compressor Fault, Oil sensor fault (Comp2)"),
    156: ("H28", "Compressor Fault. Oil sensor (connection failure)"),
    159: ("H31", "Compressor Fault. IPM trip (IMP current on temperature)"),
    193: ("L01", "Setting Error, Indoor unit group setting error"),
    194: ("L02", "Setting Error, Indoor/outdoor unit type/model miss- matched"),
    195: ("L03", "Duplication of main indoor unit address in group control"),
    196: ("L04", "Duplication of outdoor unit system address"),
    197: (
        "L05",
        (
            "2 or more controllers have been set as 'priority' in one system - "
            "shown on controllers set as 'priority'"
        ),
    ),
    198: (
        "L06",
        (
            "2 or more controllers have been set as 'priority' in one system - "
            "shown on controllers not set as 'priority'"
        ),
    ),
    199: ("L07", "Group wiring connected on and individual indoor unit"),
    200: ("L08", "Indoor unit address/group not set"),
    201: ("L09", "Indoor unit capacity code not set"),
    202: ("L10", "Outdoor unit capacity code not set"),
    203: ("L11", "Group control wiring incorrect"),
    205: ("L13", "Indoor unit type setting error, capacity"),
    207: ("L15", "Indoor unit paring fault"),
    208: ("L16", "Water heat exch unit setting failure"),
    209: ("L17", "Miss-match of outdoor unit with different refrigerant"),
    210: ("L18", "4-way valve failure"),
    211: ("L19", "Water heat exch unit duplicated address"),
    213: ("L21", "Gas type setup failure"),
    217: ("L25", "Indoor unit, hydrokit model, Unmatched remote controller"),
    225: ("P01", "Indoor unit fault, Fan motor thermal overload"),
    226: (
        "P02",
        "Outdoor unit fault, Compressor motor thermal overload, over or under voltage",
    ),
    227: (
        "P03",
        (
            "Outdoor unit fault, Compressor discharge temperature too high "
            "(Comp1) over 111 ºC. Low on ref gas, exp valve, pipework damage."
        ),
    ),
    228: ("P04", "Outdoor unit fault, High pressure trip"),
    229: (
        "P05",
        (
            "Outdoor unit fault, Open phase on power supply. Check power on each "
            "phase, inverter pcb, control pcb"
        ),
    ),
    231: ("P07", "Indoor unit, hydrokit model, Abnormal internal heater overload"),
    233: (
        "P09",
        (
            "Indoor unit fault, air-to-air unit: Ceiling panel incorrectly wired, "
            "hydrokit model: Abnormal water flow"
        ),
    ),
    234: ("P10", "Indoor unit fault, Condensate float switch opened"),
    235: ("P11", "Air-to-water indoor unit low temp (frost protection) fault"),
    236: (
        "P12",
        (
            "Indoor unit fault, air-to-air unit: Fan DC motor fault, hydrokit "
            "model: Abnormal water pump speed"
        ),
    ),
    238: ("P14", "Input from leak detector (If fitted)"),
    239: (
        "P15",
        (
            "Refrigerant loss, high discharge temp and EEV wide open and low "
            "compressor current draw."
        ),
    ),
    240: ("P16", "Outdoor unit fault, Open phase on compressor power supply"),
    241: (
        "P17",
        (
            "Outdoor unit fault, Compressor discharge temperature too high "
            "(Comp2) over 111 degC. Low on ref gas, exp valve, pipework damage."
        ),
    ),
    242: ("P18", "Outdoor unit fault, By-pass valve failure"),
    243: (
        "P19",
        (
            "Outdoor unit fault, 4 way valve failure, i/door temp rises in "
            "cooling or fills in heating. Check wiring, coil, pcb output, valve "
            "operation."
        ),
    ),
    244: (
        "P20",
        (
            "Ref gas, high temp/pressure fault, heat exch temp high C2, 55-60 "
            "degC, cooling over-load, sensor fault."
        ),
    ),
    246: (
        "P22",
        (
            "Outdoor unit fan motor fault, fan blade jammed, check connections, "
            "does fan turn freely, motor resistance 30-40ohm on each pair, no fan "
            "fault, yes pcb fault."
        ),
    ),
    247: (
        "P23",
        (
            "Air-to-water interlock warning, within 30 seconds after the water "
            "pump start command, the interlock does not turn ON or the interlock "
            "turns OFF during water pump operation (interlock signal by flow "
            "switch and/or differential pressure switch, depending on the model)"
        ),
    ),
    250: (
        "P26",
        (
            "Outdoor unit fault, Compressor overcurrent - check winding "
            "resistance, Inverter failure - check internal resistance term HIC + "
            "& - to UVW 200-300Kohm or more"
        ),
    ),
    252: (
        "P29",
        (
            "Outdoor unit fault, Inverter circuit fault - Motor- current "
            "Detection Circuit (MDC) fault, check comp windings, sensors C1 & TS, "
            "if ok possible pcb failure."
        ),
    ),
    253: (
        "P30",
        "Indoor unit fault, System controller detected fault on sub indoor unit",
    ),
    255: ("P31", "Simultaneous operation multi control fault, Group controller fault"),
}

PANASONIC: Final = BrandTable(
    key="panasonic",
    name="Panasonic",
    device_id=0x1500,
    modes={
        0: Mode.AUTO,
        1: Mode.HEAT,
        2: Mode.DRY,
        3: Mode.FAN,
        4: Mode.COOL,
    },
    fan_speeds={
        0: FanSpeed.AUTO,
        1: FanSpeed.LOW,
        2: FanSpeed.MEDIUM,
        3: FanSpeed.HIGH,
    },
    vane_positions={
        0: VanePosition.AUTO,
        1: VanePosition.POSITION_1,
        2: VanePosition.POSITION_2,
        3: VanePosition.POSITION_3,
        4: VanePosition.POSITION_4,
        5: VanePosition.POSITION_5,
        10: VanePosition.SWING,
    },
    # Section 4.2. The manual also documents registers above 1000 (machine
    # mode, forced thermo off and others); none is modelled, and neither are
    # the filter, auto mode, demand rate and indoor unit count registers.
    # Register 5 can be written on this gateway; the library only reads it.
    registers=COMMON_REGISTERS
    | {
        Register.SETPOINT_MAX,
        Register.SETPOINT_MIN,
        Register.WINDOW_OPEN,
        Register.AUTO_MODE,
        Register.WINDOW_CONTACT_DISABLING,
        Register.FILTER_RESET,
        Register.FILTER_STATUS,
        Register.SWITCH_VALUE,
        Register.INPUT_REFERENCE_TEMPERATURE,
        Register.RETURN_PATH_TEMPERATURE,
        Register.INDOOR_UNIT_COUNT,
        Register.ERROR_ADDRESS,
        Register.OUTDOOR_DEMAND_RATE,
        Register.OUTDOOR_DEMAND_RATE_MAX,
        Register.OUTDOOR_DEMAND_RATE_MIN,
        Register.BLOCK_PERIODIC_SENDINGS,
        Register.GATEWAY_RESET,
    },
    # Register 4: 16..32 °C, until registers 24 and 25 report the unit's own.
    setpoint_min=16.0,
    setpoint_max=32.0,
    errors=_ERRORS,
)
