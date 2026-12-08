# Copyright (c) 2026 Timothy (TimoPtr)
"""Single-unit gateways of brands whose register map is a subset of MHI's."""

import pytest
from modbus_connection import IllegalDataAddressError
from modbus_connection.mock import MockModbusUnit, WriteEvent

from intesis_gw_modbus.brands.daikin import DAIKIN
from intesis_gw_modbus.brands.hitachi import HITACHI
from intesis_gw_modbus.brands.mhi import MHI
from intesis_gw_modbus.enums import (
    ErrorState,
    FanSpeed,
    Feature,
    Mode,
    TemperatureFormat,
    VanePosition,
)
from intesis_gw_modbus.errors import UnsupportedFeatureError, UnsupportedValueError
from intesis_gw_modbus.single_unit.device import IntesisSingleUnitGateway

from .conftest import DAIKIN_REGISTERS, HITACHI_REGISTERS, seed_registers


def seed_only(unit: MockModbusUnit, registers: dict[int, int]) -> None:
    """Seed these registers and refuse a read of any other, as the gateway does."""
    seed_registers(unit, registers)
    for address in set(range(100)) - set(registers):
        unit.fail_read(address, IllegalDataAddressError())


def daikin(unit: MockModbusUnit) -> IntesisSingleUnitGateway:
    seed_only(unit, DAIKIN_REGISTERS)
    return IntesisSingleUnitGateway(
        unit, brand=DAIKIN, temperature_format=TemperatureFormat.CELSIUS
    )


def hitachi(unit: MockModbusUnit) -> IntesisSingleUnitGateway:
    seed_only(unit, HITACHI_REGISTERS)
    return IntesisSingleUnitGateway(
        unit, brand=HITACHI, temperature_format=TemperatureFormat.DECICELSIUS
    )


def test_mhi_supports_every_optional_feature(mock_modbus_unit: MockModbusUnit) -> None:
    d = IntesisSingleUnitGateway(
        mock_modbus_unit, brand=MHI, temperature_format=TemperatureFormat.CELSIUS
    )
    assert d.supported_features == frozenset(Feature)


def test_daikin_supported_features(mock_modbus_unit: MockModbusUnit) -> None:
    assert daikin(mock_modbus_unit).supported_features == {
        Feature.UNDERVOLTAGE_HOURS,
        Feature.BLOCK_PERIODIC_SENDINGS,
        Feature.ERROR_ADDRESS,
    }


def test_hitachi_supported_features(mock_modbus_unit: MockModbusUnit) -> None:
    assert hitachi(mock_modbus_unit).supported_features == {
        Feature.SETPOINT_LIMITS,
        Feature.WINDOW_STATUS,
        Feature.RETURN_PATH_TEMPERATURE,
        Feature.BUS_MASTER,
        Feature.ERROR_RESET,
        Feature.GATEWAY_RESET,
        Feature.ERROR_ADDRESS,
    }


async def test_daikin_reads_only_its_documented_registers(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    """The mock refuses every other address, as the gateway is said to."""
    d = daikin(mock_modbus_unit)
    report = await d.async_update()
    assert not report.failed
    assert report.updated == {"control", "limits", "status", "diagnostics"}
    assert d.power is True
    assert d.mode is Mode.COOL
    assert d.fan_speed is FanSpeed.HIGH
    assert d.vane is VanePosition.POSITION_5
    assert d.setpoint == 22.0
    assert d.current_temperature == 24.0
    assert d.real_setpoint == 22.0
    assert d.external_temperature is None
    assert d.max_fan_speeds == 3
    assert d.operation_hours == 321
    assert d.undervoltage_hours == 3
    assert d.error_address == 0
    assert d.block_periodic_sendings is False
    assert d.software_version == "15"


async def test_daikin_has_no_value_for_what_it_does_not_document(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = daikin(mock_modbus_unit)
    await d.async_update()
    assert d.window_open is None
    assert d.control_lock is None
    assert d.is_master is None
    assert d.outdoor_intake_temperature is None
    assert d.input_reference_temperature is None
    assert d.return_path_temperature is None


async def test_daikin_offers_what_its_manual_lists(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = daikin(mock_modbus_unit)
    await d.async_update()
    assert d.available_fan_speeds == (
        FanSpeed.AUTO,
        FanSpeed.LOW,
        FanSpeed.MEDIUM,
        FanSpeed.HIGH,
    )
    assert d.available_vane_positions == (
        VanePosition.POSITION_1,
        VanePosition.POSITION_2,
        VanePosition.POSITION_3,
        VanePosition.POSITION_4,
        VanePosition.POSITION_5,
        VanePosition.SWING,
    )


async def test_daikin_setpoint_limits_come_from_the_manual(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    """Registers 24 and 25 are not documented, the range 16..31 °C is."""
    d = daikin(mock_modbus_unit)
    await d.async_update()
    assert (d.setpoint_min, d.setpoint_max) == (16.0, 31.0)
    await d.async_set_setpoint(31)
    assert mock_modbus_unit.holding[4] == 31
    with pytest.raises(UnsupportedValueError):
        await d.async_set_setpoint(32)
    with pytest.raises(UnsupportedValueError):
        await d.async_set_setpoint(15)


async def test_daikin_writes(mock_modbus_unit: MockModbusUnit) -> None:
    d = daikin(mock_modbus_unit)
    await d.async_update()
    await d.async_set_vane(VanePosition.POSITION_5)
    await d.async_set_block_periodic_sendings(blocked=True)
    await d.async_set_external_temperature(23)
    assert mock_modbus_unit.holding[3] == 5
    assert mock_modbus_unit.holding[97] == 1
    assert mock_modbus_unit.holding[22] == 23
    with pytest.raises(UnsupportedValueError):
        await d.async_set_fan_speed(FanSpeed.POWERFUL)


async def test_daikin_refuses_what_it_has_no_register_for(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = daikin(mock_modbus_unit)
    await d.async_update()
    events: list[WriteEvent] = []
    mock_modbus_unit.on_write(events.append)
    with pytest.raises(UnsupportedFeatureError, match="register 45"):
        await d.async_reset_error()
    with pytest.raises(UnsupportedFeatureError, match="register 99"):
        await d.async_reset_gateway()
    with pytest.raises(UnsupportedFeatureError, match="register 98"):
        await d.async_set_master(master=True)
    assert not events


async def test_daikin_raw_read_stays_within_the_manual(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = daikin(mock_modbus_unit)
    raw = await d.async_read_raw()
    # Register 26 is documented, but nothing models the left/right vane yet
    assert set(raw["holding"]) == set(DAIKIN_REGISTERS) - {26}
    assert set((await d.async_read_raw(("identity",)))["holding"]) == {48, 49, 50}


async def test_an_undocumented_register_is_refused(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    """What makes the tests here prove that nothing else is read."""
    daikin(mock_modbus_unit)
    with pytest.raises(IllegalDataAddressError):
        await mock_modbus_unit.read_holding_registers(24, 1)


async def test_daikin_error_is_decoded_with_its_own_table(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = daikin(mock_modbus_unit)
    mock_modbus_unit.holding[11] = 150
    await d.async_update()
    error = d.error
    assert error is not None
    assert error.state is ErrorState.UNIT_ERROR
    assert error.remote_code == "U5"


async def test_hitachi_reads_only_its_documented_registers(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = hitachi(mock_modbus_unit)
    report = await d.async_update()
    assert not report.failed
    assert report.updated == {
        "control",
        "limits",
        "window",
        "temperatures",
        "status",
        "diagnostics",
    }
    assert d.mode is Mode.HEAT
    assert d.fan_speed is FanSpeed.POWERFUL
    assert d.vane is VanePosition.POSITION_7
    assert d.setpoint == 21.5
    assert (d.setpoint_min, d.setpoint_max) == (17.0, 32.0)
    assert d.window_open is False
    assert d.return_path_temperature == 24.0
    assert d.is_master is True
    assert d.error_address == 0


async def test_hitachi_has_no_value_for_what_it_does_not_document(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = hitachi(mock_modbus_unit)
    await d.async_update()
    assert d.control_lock is None
    assert d.undervoltage_hours is None
    assert d.block_periodic_sendings is None
    assert d.outdoor_intake_temperature is None
    assert d.input_reference_temperature is None


async def test_hitachi_writes(mock_modbus_unit: MockModbusUnit) -> None:
    d = hitachi(mock_modbus_unit)
    await d.async_update()
    await d.async_set_fan_speed(FanSpeed.POWERFUL)
    await d.async_set_vane(VanePosition.POSITION_6)
    await d.async_set_setpoint(32)
    await d.async_set_master(master=False)
    await d.async_reset_error()
    await d.async_reset_gateway()
    assert mock_modbus_unit.holding[2] == 4
    assert mock_modbus_unit.holding[3] == 6
    assert mock_modbus_unit.holding[4] == 320
    assert mock_modbus_unit.holding[98] == 0
    assert mock_modbus_unit.holding[45] == 1
    assert mock_modbus_unit.holding[99] == 1
    with pytest.raises(UnsupportedFeatureError, match="register 97"):
        await d.async_set_block_periodic_sendings(blocked=True)


async def test_hitachi_setpoint_limits_fall_back_to_the_manual(
    mock_modbus_unit: MockModbusUnit,
) -> None:
    d = hitachi(mock_modbus_unit)
    mock_modbus_unit.holding[24] = 0x8000
    mock_modbus_unit.holding[25] = 0x8000
    await d.async_update()
    assert (d.setpoint_min, d.setpoint_max) == (16.0, 32.0)


def test_a_missing_register_is_also_an_unsupported_value() -> None:
    """Callers that catch UnsupportedValueError keep catching the new error."""
    assert issubclass(UnsupportedFeatureError, UnsupportedValueError)
