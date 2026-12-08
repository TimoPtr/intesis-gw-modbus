# Copyright (c) 2026 Timothy (TimoPtr)
"""Panasonic, Toshiba, Samsung, Hisense, Mitsubishi Electric and LG gateways."""

import pytest
from modbus_connection import IllegalDataAddressError
from modbus_connection.mock import MockModbusUnit

from intesis_gw_modbus import MODELS, model_for_device_id
from intesis_gw_modbus.brands import BRANDS
from intesis_gw_modbus.brands.base import BrandTable
from intesis_gw_modbus.brands.hisense import HISENSE
from intesis_gw_modbus.brands.lg import LG
from intesis_gw_modbus.brands.mitsubishi_electric import MITSUBISHI_ELECTRIC
from intesis_gw_modbus.brands.panasonic import PANASONIC
from intesis_gw_modbus.brands.samsung import SAMSUNG
from intesis_gw_modbus.brands.toshiba import TOSHIBA
from intesis_gw_modbus.enums import (
    FanSpeed,
    Feature,
    Mode,
    TemperatureFormat,
    VanePosition,
)
from intesis_gw_modbus.models import KNOWN_DEVICE_IDS
from intesis_gw_modbus.single_unit.device import IntesisSingleUnitGateway
from intesis_gw_modbus.temperature import INIT_VALUE

SHARED = {*range(12), 13, 14, 15, 21, 22, 23, 49, 50}

type Case = tuple[BrandTable, str, int, set[int], tuple[float, float]]

# Manual revision and section, model, device id, the addresses the manual
# documents on top of the shared ones, and the setpoint range of register 4.
CASES = [
    pytest.param(
        (
            PANASONIC,
            "INMBSPAN001R000",
            0x1500,
            {24, 25, 31, 37, 40, 43, 44, 48, 65, 66, 67, 81, 82, 83, 84, 97, 99},
            (16.0, 32.0),
        ),
        id="panasonic",  # manual v2.8 section 4.2
    ),
    pytest.param(
        (TOSHIBA, "INMBSTOS001R000", 0x1F00, {97}, (16.0, 32.0)),
        id="toshiba",  # manual r2.9 section 4.2
    ),
    pytest.param(
        (
            SAMSUNG,
            "INMBSSAM001R000",
            0x1200,
            {26, 66, 67, 81, 97, 98, 99},
            (18.0, 30.0),
        ),
        id="samsung",  # manual section 4.2
    ),
    pytest.param(
        (
            HISENSE,
            "INMBSHIS001R000",
            0x2B00,
            {24, 25, 31, 34, 45, 48, 66, 81, 98, 99},
            (16.0, 32.0),
        ),
        id="hisense",  # manual section 3.2
    ),
    pytest.param(
        (MITSUBISHI_ELECTRIC, "INMBSMIT001I000", 0x0500, {97}, (16.0, 32.0)),
        id="mitsubishi_electric",  # manual r2.8 section 3.2
    ),
    pytest.param(
        (
            LG,
            "INMBSLGE001R000",
            0x1000,
            {24, 25, 26, 27, 31, 48, 53, 54, 65, 97, 98, 99},
            (16.0, 30.0),
        ),
        id="lg",  # manual section 4.2
    ),
]


def healthy(brand: BrandTable) -> dict[int, int]:
    """A value for every register the brand documents, on x1 °C."""
    values: dict[int, int] = dict.fromkeys(map(int, brand.registers), 0)
    values |= {
        0: 1,  # on
        1: 4,  # cool
        2: 1,  # low
        3: 10,  # swing
        4: 22,
        5: 24,
        9: 321,
        13: 30,
        21: 3,
        22: INIT_VALUE,
        23: 22,
        49: brand.device_id or 0,
        50: 0x0010,
    }
    return {address: values[address] for address in brand.registers}


def gateway(unit: MockModbusUnit, brand: BrandTable) -> IntesisSingleUnitGateway:
    """A gateway that refuses every address its manual does not document."""
    seeded = healthy(brand)
    for address, value in seeded.items():
        unit.holding[address] = value
    for address in set(range(100)) - set(seeded):
        unit.fail_read(address, IllegalDataAddressError())
    return IntesisSingleUnitGateway(
        unit, brand=brand, temperature_format=TemperatureFormat.CELSIUS
    )


@pytest.mark.parametrize("case", CASES)
def test_table(case: Case) -> None:
    brand, model, device_id, own, limits = case
    assert BRANDS[brand.key] is brand
    assert brand.device_id == device_id
    assert brand.registers == SHARED | own
    assert (brand.setpoint_min, brand.setpoint_max) == limits
    assert brand.modes == {
        0: Mode.AUTO,
        1: Mode.HEAT,
        2: Mode.DRY,
        3: Mode.FAN,
        4: Mode.COOL,
    }
    assert MODELS[model].brand is brand
    assert model_for_device_id(device_id) is MODELS[model]
    assert device_id not in KNOWN_DEVICE_IDS


@pytest.mark.parametrize("case", CASES)
async def test_gateway_reads_only_its_documented_registers(
    mock_modbus_unit: MockModbusUnit, case: Case
) -> None:
    brand, _, device_id, own, limits = case
    d = gateway(mock_modbus_unit, brand)
    report = await d.async_update()
    assert not report.failed
    assert d.device_id == device_id
    assert d.software_version == "16"
    assert d.power is True
    assert d.mode is Mode.COOL
    assert d.fan_speed is brand.fan_speeds[1]
    assert d.vane is VanePosition.SWING
    assert d.setpoint == 22.0
    assert d.current_temperature == 24.0
    if 24 not in own:
        assert (d.setpoint_min, d.setpoint_max) == limits
    raw = await d.async_read_raw()
    assert set(raw["holding"]) <= brand.registers


async def test_samsung_gateway_disablement_is_as_its_manual_prints_it(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    # Manual v1.5 section 4.2, register 7: "0: Gateway disabled (Default)",
    # "1: Gateway enabled", the reverse of every other manual. Followed as
    # printed; not checked on a gateway.
    d = gateway(mock_modbus_unit, SAMSUNG)
    mock_modbus_unit.holding[7] = 1
    await d.async_update()
    assert d.gateway_disabled is False
    await d.async_set_gateway_disabled(True)
    assert mock_modbus_unit.holding[7] == 0
    await d.async_update()
    assert d.gateway_disabled is True
    await d.async_set_gateway_disabled(False)
    assert mock_modbus_unit.holding[7] == 1


@pytest.mark.parametrize("brand", [b for b in BRANDS.values() if b is not SAMSUNG])
async def test_gateway_disablement_elsewhere(
    mock_modbus_unit: MockModbusUnit, brand: BrandTable
) -> None:
    d = gateway(mock_modbus_unit, brand)
    mock_modbus_unit.holding[7] = 1
    await d.async_update()
    assert d.gateway_disabled is True
    await d.async_set_gateway_disabled(False)
    assert mock_modbus_unit.holding[7] == 0


@pytest.mark.parametrize("brand", [b for b in BRANDS.values() if not b.fan_speed_sets])
@pytest.mark.parametrize("count", [None, 1, 2, 3])
async def test_every_fan_speed_is_offered_whatever_the_unit_reports(
    mock_modbus_unit: MockModbusUnit, brand: BrandTable, count: int | None
) -> None:
    # Only the MHI manual says which codes a unit with fewer speeds uses, so
    # register 21 must not hide a speed of another brand.
    d = gateway(mock_modbus_unit, brand)
    mock_modbus_unit.holding[21] = INIT_VALUE if count is None else count
    await d.async_update()
    assert d.max_fan_speeds == count
    assert d.available_fan_speeds == tuple(brand.fan_speeds.values())
    highest = max(brand.fan_speeds)
    await d.async_set_fan_speed(brand.fan_speeds[highest])
    assert mock_modbus_unit.holding[2] == highest


def test_fan_speeds() -> None:
    three = {0: FanSpeed.AUTO, 1: FanSpeed.LOW, 2: FanSpeed.MEDIUM, 3: FanSpeed.HIGH}
    assert PANASONIC.fan_speeds == three
    assert TOSHIBA.fan_speeds == three
    assert SAMSUNG.fan_speeds == three
    # "Super-high" in the manual, as on a Hitachi gateway
    assert HISENSE.fan_speeds == three | {4: FanSpeed.POWERFUL}
    # "Low", "Mid-1", "Mid-2", "High"
    assert MITSUBISHI_ELECTRIC.fan_speeds == {
        0: FanSpeed.AUTO,
        1: FanSpeed.LOW,
        2: FanSpeed.MEDIUM_1,
        3: FanSpeed.MEDIUM_2,
        4: FanSpeed.HIGH,
    }


def test_lg_names_its_fan_speeds_by_number() -> None:
    # "1..7: Pos. 1 .. Pos. 7" in the manual
    assert LG.fan_speeds == {0: FanSpeed.AUTO} | {
        n: FanSpeed(f"speed_{n}") for n in range(1, 8)
    }


def test_lg_vane_can_stop_and_swirl() -> None:
    # The manual has "No Swing" at 0, positions 1 to 4, "Swing" at 10, "Swirl" at 11
    assert LG.vane_positions == {
        0: VanePosition.NO_SWING,
        **positions(4),
        10: VanePosition.SWING,
        11: VanePosition.SWIRL,
    }


def positions(count: int) -> dict[int, VanePosition]:
    return {n: VanePosition(f"position_{n}") for n in range(1, count + 1)}


def test_vane_positions() -> None:
    swing = {10: VanePosition.SWING}
    auto = {0: VanePosition.AUTO}
    assert PANASONIC.vane_positions == auto | positions(5) | swing
    assert TOSHIBA.vane_positions == positions(7) | swing
    assert SAMSUNG.vane_positions == auto | swing
    assert HISENSE.vane_positions == positions(7) | swing
    assert MITSUBISHI_ELECTRIC.vane_positions == auto | positions(5) | swing


def test_supported_features(mock_modbus_unit: MockModbusUnit) -> None:
    def features(brand: BrandTable) -> frozenset[Feature]:
        return IntesisSingleUnitGateway(
            mock_modbus_unit, brand=brand, temperature_format=TemperatureFormat.CELSIUS
        ).supported_features

    assert features(TOSHIBA) == {Feature.BLOCK_PERIODIC_SENDINGS}
    assert features(MITSUBISHI_ELECTRIC) == {Feature.BLOCK_PERIODIC_SENDINGS}
    assert features(PANASONIC) == {
        Feature.ERROR_ADDRESS,
        Feature.SETPOINT_LIMITS,
        Feature.WINDOW_STATUS,
        Feature.INPUT_REFERENCE_TEMPERATURE,
        Feature.RETURN_PATH_TEMPERATURE,
        Feature.BLOCK_PERIODIC_SENDINGS,
        Feature.GATEWAY_RESET,
    }
    assert features(SAMSUNG) == {
        Feature.ERROR_ADDRESS,
        Feature.RETURN_PATH_TEMPERATURE,
        Feature.BLOCK_PERIODIC_SENDINGS,
        Feature.BUS_MASTER,
        Feature.GATEWAY_RESET,
    }
    assert features(LG) == {
        Feature.SETPOINT_LIMITS,
        Feature.WINDOW_STATUS,
        Feature.INPUT_REFERENCE_TEMPERATURE,
        Feature.BLOCK_PERIODIC_SENDINGS,
        Feature.BUS_MASTER,
        Feature.GATEWAY_RESET,
    }
    assert features(HISENSE) == {
        Feature.ERROR_ADDRESS,
        Feature.SETPOINT_LIMITS,
        Feature.WINDOW_STATUS,
        Feature.RETURN_PATH_TEMPERATURE,
        Feature.BUS_MASTER,
        Feature.ERROR_RESET,
        Feature.GATEWAY_RESET,
    }


def test_a_brand_that_cannot_be_told_apart_stays_unsupported() -> None:
    # The two Fujitsu gateways share a device id but not a register map.
    assert KNOWN_DEVICE_IDS == {0x0D00: "Fujitsu"}


def test_error_tables() -> None:
    # Panasonic: the manual prints the value in hexadecimal
    assert len(PANASONIC.errors) == 155
    assert PANASONIC.errors[0x0A] == ("A10", "GHP - High exhaust gas temp")
    assert PANASONIC.errors[252][0] == "P29"
    assert len(TOSHIBA.errors) == 137
    assert TOSHIBA.errors[33] == ("C01", "Duplicated setting of control address")
    assert len(SAMSUNG.errors) == 53
    assert SAMSUNG.errors[101] == ("101", "Indoor unit communication error")
    assert all(remote == str(code) for code, (remote, _) in SAMSUNG.errors.items())
    assert len(HISENSE.errors) == 42
    assert HISENSE.errors[238] == ("EE", "Water temperature abnormal")
    assert all(int(remote, 16) == code for code, (remote, _) in HISENSE.errors.items())
    assert len(MITSUBISHI_ELECTRIC.errors) == 45
    assert MITSUBISHI_ELECTRIC.errors[1102] == ("1102", "Discharge Temperature high")
    for brand in (PANASONIC, TOSHIBA, SAMSUNG, HISENSE, MITSUBISHI_ELECTRIC):
        assert not {0, 65532, 65535} & set(brand.errors)
