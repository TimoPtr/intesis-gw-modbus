# Copyright (c) 2026 Timothy (TimoPtr)
"""Samsung NASA lines (INMBSSAM001R000)."""

from typing import Final

from intesis_gw_modbus.enums import FanSpeed, Mode, VanePosition
from intesis_gw_modbus.registers import COMMON_REGISTERS, Register

from .base import BrandTable

# Single-unit manual v1.5 section 7, transcribed verbatim. The remote
# controller shows the same number. The manual has one more row, "EA"
# (Configuration error), for which it gives no numeric value; it is left out.
_ERRORS: Final = {
    101: ("101", "Indoor unit communication error"),
    102: (
        "102",
        (
            "Indoor unit/outdoor unit communication time- out error; errors in "
            "more than 6 packets."
        ),
    ),
    121: ("121", "Indoor temperature sensor (open/short)."),
    122: ("122", "Indoor unit evaporator-in sensor (open/short)"),
    128: ("128", "Indoor unit evaporator-in disconnection. (sensor displacement)"),
    129: ("129", "Indoor unit evaporator-out separation."),
    153: ("153", "Indoor floating switch secondary detection"),
    201: ("201", "Unit Miss Match indoor/outdoor"),
    202: ("202", "Indoor/outdoor communication error (1 min)"),
    203: ("203", "Comm. error between indoor/outdoor INV<>MAIN MICOM (1 min)"),
    221: ("221", "Outdoor temperature sensor error"),
    231: ("231", "Condenser temperature sensor error"),
    237: ("237", "Condenser temperature error"),
    251: ("251", "Inverter Emission temperature sensor error"),
    320: ("320", "OPL sensor error"),
    402: ("402", "Detection of outdoor freezing when compressor stop"),
    404: ("404", "Overload Protection of Outdoor when compressor stop"),
    419: ("419", "EEV Open error (Electronic Evaporation Valve)"),
    422: ("422", "EEV Close error"),
    425: ("425", "Power Cable Miss connection"),
    440: ("440", "Heating operation blocked"),
    441: ("441", "Cooling operation blocked"),
    461: ("461", "Inverter Compressor startup error"),
    462: ("462", "Inverter total current error / PFC over current error"),
    463: ("463", "OLP Heat Sink error"),
    464: ("464", "Inverter IPM over current error"),
    465: ("465", "Compressor V limit error"),
    466: ("466", "DC LINK over/low voltage error"),
    467: ("467", "Inverter compressor rotation error"),
    468: ("468", "Inverter current sensor error"),
    469: ("469", "Inverter DC LINK voltage sensor error"),
    471: ("471", "Inverter OTP error / Inverter EEPROM read/write error"),
    472: ("472", "AC Zero crossing signal out error"),
    473: ("473", "Compressor Lock error"),
    474: ("474", "Heat Sink sensor error"),
    475: ("475", "Outdoor Fan 2 error"),
    484: ("484", "PFC Overload error"),
    485: ("485", "Input current sensor error"),
    500: ("500", "Heat Sink Over Heat error"),
    554: ("554", "Gas leak detector"),
    556: ("556", "Outdoor unit Capacity Setup option error"),
    557: ("557", "Option Code Miss match indoor units"),
    601: (
        "601",
        (
            "Communication error between wired remote and indoor unit. (When "
            "communication has stopped for 3 minutes after detecting indoor unit "
            "and wired remote control)"
        ),
    ),
    602: (
        "602",
        (
            "Communication error between the Master and Slave wired remote "
            "controller. (Only one Master and one Slave can exist)."
        ),
    ),
    604: (
        "604",
        "Tracking 10 or more errors between wired remote control and indoor unit.",
    ),
    606: (
        "606",
        (
            "-COM1, Com2 crossing connection error. -When wired remote is "
            "connected to indoor unit COM1 (F1, F2) terminals."
        ),
    ),
    607: (
        "607",
        (
            "-Multiple Master error. (When using Master remote control). -Error "
            "occurs when two wired remotes are both set as Master in one COM "
            "line."
        ),
    ),
    609: (
        "609",
        (
            "Indoor unit is not installed. (when the indoor unit is not detected "
            "after outside gearing option setting and tracking are finished). In "
            "case of using outside gear control."
        ),
    ),
    618: (
        "618",
        (
            "-Exceeded maximum no. of installation for indoor units. -A reset is "
            "required after checking the number of indoor unit."
        ),
    ),
    619: (
        "619",
        (
            "-Mixed installations for °C/F° indoor unit. (Only detected on master "
            "wired remote control). -Error occurs when mixed indoor units of °C "
            "and °F settings are installed."
        ),
    ),
    620: (
        "620",
        (
            "-Wired remote control °C/°F setting error. -This error occurs if the "
            "indoor unit is set in °C while the wired remote is set in °F or vice "
            "versa."
        ),
    ),
    621: (
        "621",
        (
            "This error occurs when the option setting of the Master and Slave "
            "wired remote controls are different from each other."
        ),
    ),
    627: (
        "627",
        (
            "Slave wired remote control installation error (when two Slave wired "
            "remote controls are installed)."
        ),
    ),
}

SAMSUNG: Final = BrandTable(
    key="samsung",
    name="Samsung",
    device_id=0x1200,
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
    # Register 3 only takes auto and swing.
    vane_positions={0: VanePosition.AUTO, 10: VanePosition.SWING},
    # Section 4.2. The gateway has no switch value register (48). Registers
    # 26 (left/right vane) and 67 (indoor unit count) are not modelled.
    registers=COMMON_REGISTERS
    | {
        Register.VANE_LEFT_RIGHT,
        Register.RETURN_PATH_TEMPERATURE,
        Register.INDOOR_UNIT_COUNT,
        Register.ERROR_ADDRESS,
        Register.BLOCK_PERIODIC_SENDINGS,
        Register.MASTER,
        Register.GATEWAY_RESET,
    },
    # Register 7: "0: Gateway disabled (Default)", "1: Gateway enabled", the
    # reverse of every other manual. Followed as printed; not checked on a
    # gateway.
    gateway_disabled_code=0,
    # Register 4: 18..30 °C. The gateway has no setpoint limit registers.
    setpoint_min=18.0,
    setpoint_max=30.0,
    errors=_ERRORS,
)
