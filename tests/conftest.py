# Copyright (c) 2026 Timothy (TimoPtr)
"""Register seeders shared by the tests."""

from collections.abc import Iterable

from modbus_connection.mock import MockModbusUnit

INIT_VALUE = 0x8000

# A healthy MHI single-unit gateway, DIP switches on x10 °C.
SINGLE_UNIT_REGISTERS: dict[int, int] = {
    0: 1,  # on
    1: 1,  # heat
    2: 2,  # medium
    3: 10,  # swing
    4: 215,  # setpoint 21.5 °C
    5: 203,  # ambient 20.3 °C
    6: 0,  # window contact closed
    7: 0,  # gateway enabled
    8: 0,  # remote control enabled
    9: 1234,  # operation hours
    10: 0,  # no alarm
    11: 0,  # no error
    13: 30,  # window timeout
    14: 2,  # baud rate code
    15: 1,  # slave address
    21: 4,  # four fan speeds
    22: INIT_VALUE,  # no external temperature
    23: 215,  # real setpoint
    24: 300,  # max setpoint
    25: 160,  # min setpoint
    31: 0,  # window closed
    46: 0,  # remote unlock
    48: 0x0012,  # switch value
    49: 0x0F00,  # MHI device id
    50: 0x0014,  # software version 20
    55: 3,  # undervoltage hours
    60: 125,  # outdoor intake 12.5 °C
    65: INIT_VALUE,  # no input reference
    66: 240,  # return path 24.0 °C
    81: 0,  # error address
    97: 0,  # periodic sendings not blocked
    98: 0,  # slave
}

_IDENTITY = {48, 49, 50}

# A healthy INMBSDAI001R000, DIP switches on x1 °C: only the addresses the
# Daikin manual (v1.0.1, section 5.2) documents.
DAIKIN_REGISTERS: dict[int, int] = {
    0: 1,  # on
    1: 4,  # cool
    2: 3,  # high
    3: 5,  # position 5
    4: 22,  # setpoint 22 °C
    5: 24,  # ambient 24 °C
    6: 0,
    7: 0,
    8: 0,
    9: 321,  # operation hours
    10: 0,
    11: 0,
    13: 30,
    14: 2,
    15: 1,
    21: 3,  # three fan speeds
    22: INIT_VALUE,
    23: 22,  # real setpoint
    26: 0,  # left/right vane auto
    48: 0x0012,
    49: 0x0801,  # Daikin device id
    50: 0x000F,
    55: 3,  # undervoltage counter
    81: 0,
    97: 0,
}

# A healthy INMBSHIT001R000, DIP switches on x10 °C: only the readable
# addresses the Hitachi manual (v1.6, section 4.2) documents.
HITACHI_REGISTERS: dict[int, int] = {
    0: 1,  # on
    1: 1,  # heat
    2: 4,  # super-high
    3: 7,  # position 7
    4: 215,  # setpoint 21.5 °C
    5: 203,  # ambient 20.3 °C
    6: 0,
    7: 0,
    8: 0,
    9: 4321,  # operation hours
    10: 0,
    11: 0,
    13: 30,
    14: 2,
    15: 1,
    21: 4,  # four fan speeds
    22: INIT_VALUE,
    23: 215,  # real setpoint
    24: 320,  # max setpoint
    25: 170,  # min setpoint
    31: 0,  # window closed
    48: 0x0012,
    49: 0x1400,  # Hitachi device id
    50: 0x0010,
    66: 240,  # return path 24.0 °C
    81: 0,
    98: 1,  # master
}

# What an INMBSMHI001R000 (software version 16, XY bus master) reads for the
# two minutes after a reset, where it differs from normal operation. Read off
# the hardware on 2026-11-25: only the temperatures hold INIT_VALUE.
INITIALISING_OVERRIDES: dict[int, int] = {
    0: 0,  # reads off
    1: 0,  # reads auto
    2: 0,  # reads auto
    3: 0,
    4: INIT_VALUE,
    5: INIT_VALUE,
    10: 1,  # reads as an alarm
    11: 65532,  # initialising
    22: INIT_VALUE,
    23: INIT_VALUE,
    25: 180,  # the limit of the mode it reads
    46: 0,
    60: INIT_VALUE,
    65: INIT_VALUE,
    66: INIT_VALUE,
}


def seed_single_unit(unit: MockModbusUnit) -> None:
    """Seed a healthy single-unit gateway."""
    for address, value in SINGLE_UNIT_REGISTERS.items():
        unit.holding[address] = value


def seed_registers(unit: MockModbusUnit, registers: dict[int, int]) -> None:
    """Seed a gateway with exactly these holding registers."""
    for address, value in registers.items():
        unit.holding[address] = value


def seed_initialising_single_unit(unit: MockModbusUnit) -> None:
    """Seed a single-unit gateway that is still initialising."""
    for address, value in (SINGLE_UNIT_REGISTERS | INITIALISING_OVERRIDES).items():
        unit.holding[address] = value


def seed_undetermined_single_unit(unit: MockModbusUnit) -> None:
    """
    Seed a single-unit gateway whose data registers all hold INIT_VALUE.

    The manual (r6.4, section 4.2.1) only says that some registers "indicate
    an undetermined value" while the gateway initialises. The MHI gateway that
    was measured limits this to the temperatures; this is the worst case.
    """
    for address, value in SINGLE_UNIT_REGISTERS.items():
        unit.holding[address] = value if address in _IDENTITY else INIT_VALUE
    unit.holding[11] = 65532


UNIT_STRIDE = 20

# One healthy indoor unit of a multi-unit gateway, by block offset.
INDOOR_UNIT_BLOCK: dict[int, int] = {
    0: 0,  # communication OK
    1: 1,  # on
    2: 1,  # heat
    3: 22,  # setpoint 22 °C
    4: 1,  # medium
    5: 1,  # remote controller unlocked
    6: 0,  # swing
    7: 21,  # room 21 °C
    8: 0,  # filter sign off
    9: 0,  # no error
    10: 1,  # compressor on
    11: 0,
    12: 0,
    13: 1,  # thermo on
}


def seed_multi_unit(unit: MockModbusUnit, present: Iterable[int]) -> None:
    """Seed a multi-unit gateway with the given indoor units present."""
    present = set(present)
    for number in range(128):
        base = number * UNIT_STRIDE
        for offset in range(14):
            unit.holding[base + offset] = 0
        if number in present:
            for offset, value in INDOOR_UNIT_BLOCK.items():
                unit.holding[base + offset] = value
        else:
            unit.holding[base] = 1  # communication error
    unit.holding[2994] = 0
