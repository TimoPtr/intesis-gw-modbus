# Copyright (c) 2026 Timothy (TimoPtr)
"""Brand tables."""

import pytest

from intesis_gw_modbus.brands import BRANDS, brand_for_device_id
from intesis_gw_modbus.brands.base import BrandTable
from intesis_gw_modbus.brands.daikin import DAIKIN
from intesis_gw_modbus.brands.hitachi import HITACHI
from intesis_gw_modbus.brands.mhi import MHI
from intesis_gw_modbus.enums import FanSpeed, Mode, VanePosition
from intesis_gw_modbus.errors import UnsupportedValueError


def test_registry() -> None:
    assert BRANDS["mhi"] is MHI
    assert brand_for_device_id(0x0F00) is MHI
    assert BRANDS["daikin"] is DAIKIN
    assert brand_for_device_id(0x0801) is DAIKIN
    assert BRANDS["hitachi"] is HITACHI
    assert brand_for_device_id(0x1400) is HITACHI
    assert brand_for_device_id(0x1234) is None


def test_mhi_single_unit_codes() -> None:
    assert MHI.modes[4] is Mode.COOL
    assert MHI.fan_speeds[4] is FanSpeed.POWERFUL
    assert MHI.vane_positions[10] is VanePosition.SWING


def test_mhi_multi_unit_codes() -> None:
    assert MHI.multi_modes[0] is Mode.COOL
    assert MHI.multi_fan_speeds[3] is FanSpeed.POWERFUL
    assert MHI.multi_louver_positions[0] is VanePosition.SWING


@pytest.mark.parametrize("brand", BRANDS.values(), ids=lambda b: b.key)
def test_every_code_round_trips(brand: BrandTable) -> None:
    for mapping in (
        brand.modes,
        brand.fan_speeds,
        brand.vane_positions,
        brand.multi_modes,
        brand.multi_fan_speeds,
        brand.multi_louver_positions,
    ):
        for code, value in mapping.items():
            assert brand.code_for(mapping, value) == code


def test_code_for_rejects_unmapped() -> None:
    with pytest.raises(UnsupportedValueError):
        MHI.code_for(MHI.multi_fan_speeds, FanSpeed.AUTO)


def test_mhi_error_table() -> None:
    assert len(MHI.errors) == 43
    assert MHI.errors[1] == ("E1", "Remote controller communication error")
    assert MHI.errors[63] == ("E63", "Emergency stop")
    assert all(remote == f"E{code}" for code, (remote, _) in MHI.errors.items())


def test_daikin_single_unit_codes() -> None:
    assert DAIKIN.modes == MHI.modes
    assert FanSpeed.POWERFUL not in DAIKIN.fan_speeds.values()
    assert DAIKIN.fan_speeds[3] is FanSpeed.HIGH
    assert DAIKIN.vane_positions[5] is VanePosition.POSITION_5
    assert 6 not in DAIKIN.vane_positions
    assert DAIKIN.vane_positions[10] is VanePosition.SWING
    assert (DAIKIN.setpoint_min, DAIKIN.setpoint_max) == (16.0, 31.0)


def test_daikin_error_table() -> None:
    assert len(DAIKIN.errors) == 153
    assert DAIKIN.errors[17] == ("A0", "External protection devices activated")
    assert DAIKIN.errors[160][0] == "UF"
    assert DAIKIN.errors[349] == (
        "MC",
        "Centralized remote controller address setting error",
    )


def test_hitachi_single_unit_codes() -> None:
    assert HITACHI.modes == MHI.modes
    assert HITACHI.fan_speeds[4] is FanSpeed.POWERFUL
    assert HITACHI.vane_positions[7] is VanePosition.POSITION_7
    assert HITACHI.vane_positions[10] is VanePosition.SWING
    assert (HITACHI.setpoint_min, HITACHI.setpoint_max) == (16.0, 32.0)


def test_hitachi_error_table() -> None:
    assert len(HITACHI.errors) == 42
    assert HITACHI.errors[1] == ("01", "Tripping of Protection Device")
    assert HITACHI.errors[17] == (
        "11",
        "Dust collector error / No-maintenance filter error",
    )
    assert HITACHI.errors[238] == ("EE", "Water temperature abnormal")
    # The remote controller shows the code in hexadecimal
    assert all(int(remote, 16) == code for code, (remote, _) in HITACHI.errors.items())


def test_registers_are_the_documented_addresses() -> None:
    assert MHI.registers >= {24, 25, 31, 45, 46, 55, 60, 65, 66, 97, 98, 99}
    assert not DAIKIN.registers & {24, 25, 31, 45, 46, 60, 65, 66, 98, 99}
    assert DAIKIN.registers >= {21, 22, 23, 26, 55, 81, 97}
    assert not HITACHI.registers & {26, 46, 55, 60, 65, 97}
    assert HITACHI.registers >= {24, 25, 31, 34, 45, 66, 98, 99}


def test_brands_without_a_multi_unit_table_map_nothing() -> None:
    for brand in (DAIKIN, HITACHI):
        assert not brand.multi_modes
        assert not brand.multi_fan_speeds
        assert not brand.multi_louver_positions


def test_fan_speeds_for_count() -> None:
    assert MHI.fan_speeds_for(None) is MHI.fan_speeds
    assert MHI.fan_speeds_for(4) is MHI.fan_speeds
    assert MHI.fan_speeds_for(2) == {
        0: FanSpeed.AUTO,
        1: FanSpeed.LOW,
        2: FanSpeed.HIGH,
    }
