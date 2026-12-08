# Copyright (c) 2026 Timothy (TimoPtr)
"""The single-unit gateway as a typed device."""

from collections.abc import Iterable, Mapping
from contextlib import suppress
from typing import Final

from modbus_connection import ModbusTimeoutError, ModbusUnit
from modbus_connection.model import Component, Device, Raw, UpdateReport

from intesis_gw_modbus.brands.base import BrandTable
from intesis_gw_modbus.enums import (
    ControlLock,
    FanSpeed,
    Feature,
    Mode,
    TemperatureFormat,
    VanePosition,
)
from intesis_gw_modbus.errors import (
    INIT_ERROR_CODE,
    ErrorInfo,
    UnsupportedFeatureError,
    UnsupportedValueError,
    WrongGatewayError,
    decode_error,
)
from intesis_gw_modbus.registers import Register
from intesis_gw_modbus.temperature import (
    INIT_VALUE,
    detect_temperature_format,
    from_celsius,
    setpoint_step,
    to_celsius,
)

from .components import (
    Control,
    Diagnostics,
    Identity,
    Limits,
    Lock,
    Status,
    Temperatures,
    Window,
)

READINGS: Final = ("control", "limits", "window", "lock", "temperatures", "status")
"""Sub-systems that change on their own and are polled every cycle."""

SETTINGS: Final = ("diagnostics",)
"""Sub-systems that only change when someone configures the gateway."""

CONTROL_LOCK_CODES: Final[Mapping[int, ControlLock]] = {
    0: ControlLock.REMOTE_UNLOCK,
    1: ControlLock.LOCK_ON_OFF,
    2: ControlLock.LOCK_ALL,
    3: ControlLock.REMOTE_ONLY,
}

DEFAULT_FAN_SPEED_COUNT: Final = 3

ERROR_RESET_REGISTER: Final = Register.ERROR_RESET
GATEWAY_RESET_REGISTER: Final = Register.GATEWAY_RESET
EXTERNAL_TEMPERATURE_REGISTER: Final = Register.EXTERNAL_TEMPERATURE

FEATURE_REGISTERS: Final[Mapping[Feature, Register]] = {
    Feature.SETPOINT_LIMITS: Register.SETPOINT_MAX,
    Feature.WINDOW_STATUS: Register.WINDOW_OPEN,
    Feature.CONTROL_LOCK: Register.CONTROL_LOCK,
    Feature.UNDERVOLTAGE_HOURS: Register.UNDERVOLTAGE_HOURS,
    Feature.OUTDOOR_INTAKE_TEMPERATURE: Register.OUTDOOR_INTAKE_TEMPERATURE,
    Feature.INPUT_REFERENCE_TEMPERATURE: Register.INPUT_REFERENCE_TEMPERATURE,
    Feature.RETURN_PATH_TEMPERATURE: Register.RETURN_PATH_TEMPERATURE,
    Feature.BLOCK_PERIODIC_SENDINGS: Register.BLOCK_PERIODIC_SENDINGS,
    Feature.BUS_MASTER: Register.MASTER,
    Feature.ERROR_ADDRESS: Register.ERROR_ADDRESS,
    Feature.ERROR_RESET: Register.ERROR_RESET,
    Feature.GATEWAY_RESET: Register.GATEWAY_RESET,
}
"""The register whose presence in a brand's manual gives it the feature."""

_REQUIRED_TIMEOUT: Final = 3.0
_MESSAGE_SPACING: Final = 0.02


class IntesisSingleUnitGateway(Device):
    """
    An INMBSxxx001R000 gateway and the one AC unit behind it.

    Satisfies :class:`intesis_gw_modbus.ac.AirConditioner`. Temperatures are
    degrees Celsius whatever the gateway's DIP-switch format.

    Only the registers the brand's manual documents are read and written. A
    reading the brand has no register for is ``None``, and a sub-system none
    of whose registers it documents is left out of ``readings`` and
    ``settings``, so it shows in no update report.
    """

    def __init__(
        self,
        unit: ModbusUnit,
        *,
        brand: BrandTable,
        temperature_format: TemperatureFormat,
    ) -> None:
        """Bind to a unit and ask for the timing a 9600-baud RTU link needs."""
        super().__init__(unit)
        self.brand = brand
        self._disabled_when_set = brand.gateway_disabled_code == 1
        self.temperature_format = temperature_format
        unit.require_timeout(_REQUIRED_TIMEOUT)
        unit.set_message_spacing(_MESSAGE_SPACING)
        self.control = Control(unit)
        self.limits = Limits(unit)
        self.window = Window(unit)
        self.lock = Lock(unit)
        self.identity = Identity(unit)
        self.diagnostics = Diagnostics(unit)
        self.status = Status(unit)
        self.temperatures = Temperatures(unit)
        self._documented(("identity",))
        self.readings = self._documented(READINGS)
        """The sub-systems of ``READINGS`` this brand has registers for."""
        self.settings = self._documented(SETTINGS)
        """The sub-systems of ``SETTINGS`` this brand has registers for."""

    def _documented(self, names: Iterable[str]) -> tuple[str, ...]:
        """Narrow each sub-system to the brand's registers; name what is left."""
        kept: list[str] = []
        for name in names:
            component: Component = getattr(self, name)
            fields = [
                field
                for field, declared in component.declared_fields.items()
                if declared.address in self.brand.registers
            ]
            if len(fields) < len(component.declared_fields):
                component.restrict_fields(fields)
            if fields:
                kept.append(name)
        return tuple(kept)

    @property
    def supported_features(self) -> frozenset[Feature]:
        """The optional readings and commands this brand has a register for."""
        return frozenset(
            feature
            for feature, register in FEATURE_REGISTERS.items()
            if register in self.brand.registers
        )

    def _require(self, register: Register) -> None:
        """Refuse a write to a register the brand's manual does not document."""
        if register not in self.brand.registers:
            raise UnsupportedFeatureError(
                f"{self.brand.name} gateways have no register {register}"
            )

    async def _async_setup(self) -> None:
        """Read the identity block once and check it is the expected brand."""
        await self.identity.async_update()
        expected = self.brand.device_id
        if expected is not None and self.identity.device_id != expected:
            raise WrongGatewayError(
                f"device id {self.identity.device_id:#06x} is not "
                f"{self.brand.name} ({expected:#06x})"
            )

    async def async_update_readings(self) -> UpdateReport:
        """Refresh what the unit reports and does."""
        report = await self.async_poll(self.readings)
        self._follow_temperature_format()
        return report

    async def async_update_settings(self) -> UpdateReport:
        """Refresh the gateway's own behaviour switches and counters."""
        return await self.async_poll(self.settings)

    async def async_update(self) -> UpdateReport:
        """Refresh every polled sub-system."""
        report = await self.async_poll(self.readings)
        self._follow_temperature_format()
        return await self.async_poll(self.settings, report)

    def _follow_temperature_format(self) -> None:
        """
        Read and write in the format the gateway's DIP switches select now.

        The format given at construction only serves until the gateway reports
        a setpoint, which is what the format is detected from.
        """
        detected = self.detected_temperature_format
        if detected is not None:
            self.temperature_format = detected

    async def async_read_raw(self, names: Iterable[str] | None = None) -> Raw:
        """Every register this device reads, undecoded, for diagnostics."""
        if names is None:
            names = ("identity", *self.readings, *self.settings)
        return await super().async_read_raw(names)

    # -- conversions -------------------------------------------------------

    def _celsius(self, raw: int | None) -> float | None:
        return to_celsius(raw, self.temperature_format)

    def _raw(self, celsius: float) -> int:
        return from_celsius(celsius, self.temperature_format)

    @property
    def _initialising(self) -> bool:
        """
        Whether the gateway is in the two minutes after it powers up.

        The manual (r6.4, section 4.2.1) says some registers then "indicate an
        undetermined value". On an INMBSMHI001R000 only the temperatures hold
        ``INIT_VALUE``; the state of the unit reads as placeholders that look
        valid (off, auto, an alarm), so those are withheld meanwhile.
        """
        return self.control.error_code == INIT_ERROR_CODE

    # -- AirConditioner ----------------------------------------------------

    @property
    def power(self) -> bool | None:
        """Whether the unit is on."""
        return None if self._initialising else self.control.power

    @property
    def mode(self) -> Mode | None:
        """The operating mode."""
        if self._initialising:
            return None
        return _lookup(self.brand.modes, self.control.mode)

    @property
    def _fan_speed_codes(self) -> Mapping[int, FanSpeed]:
        """Register 2 codes for the speed count this unit reports."""
        count = self.max_fan_speeds
        return self.brand.fan_speeds_for(
            DEFAULT_FAN_SPEED_COUNT if count is None else count
        )

    @property
    def fan_speed(self) -> FanSpeed | None:
        """The fan speed."""
        if self._initialising:
            return None
        return _lookup(self._fan_speed_codes, self.control.fan_speed)

    @property
    def vane(self) -> VanePosition | None:
        """The vane position."""
        return _lookup(self.brand.vane_positions, self.control.vane)

    @property
    def setpoint(self) -> float | None:
        """The target temperature."""
        return self._celsius(self.control.setpoint)

    @property
    def current_temperature(self) -> float | None:
        """The ambient temperature the unit regulates on (register 5)."""
        return self._celsius(self.control.ambient_temperature)

    @property
    def setpoint_min(self) -> float:
        """The lowest setpoint the unit accepts right now."""
        value = self._celsius(self.limits.setpoint_min)
        return self.brand.setpoint_min if value is None else value

    @property
    def setpoint_max(self) -> float:
        """The highest setpoint the unit accepts right now."""
        value = self._celsius(self.limits.setpoint_max)
        return self.brand.setpoint_max if value is None else value

    @property
    def setpoint_step(self) -> float:
        """The finest setpoint step the format can express."""
        return setpoint_step(self.temperature_format)

    @property
    def available_modes(self) -> tuple[Mode, ...]:
        """The modes the brand table maps."""
        return tuple(self.brand.modes.values())

    @property
    def available_fan_speeds(self) -> tuple[FanSpeed, ...]:
        """
        Return the fan speeds the unit can be set to.

        Where the brand's manual ties the codes to the number of speeds the
        unit reports (register 21), auto plus that many. Otherwise every speed
        the manual lists: nothing says which codes a smaller unit keeps.
        """
        if not self.brand.fan_speed_sets:
            return tuple(self.brand.fan_speeds.values())
        count = self.max_fan_speeds
        if count is None:
            count = DEFAULT_FAN_SPEED_COUNT
        codes = self._fan_speed_codes
        return (
            FanSpeed.AUTO,
            *(s for code, s in codes.items() if 1 <= code <= count),
        )

    @property
    def available_vane_positions(self) -> tuple[VanePosition, ...]:
        """The vane positions the brand table maps."""
        return tuple(self.brand.vane_positions.values())

    @property
    def error(self) -> ErrorInfo | None:
        """The decoded error code register."""
        return decode_error(self.control.error_code, self.brand.errors)

    async def async_set_power(self, on: bool) -> None:  # noqa: FBT001
        """Turn the unit on or off."""
        await self.control.write("power", on)

    async def async_set_mode(self, mode: Mode) -> None:
        """Set the operating mode."""
        await self.control.write("mode", self.brand.code_for(self.brand.modes, mode))

    async def async_set_fan_speed(self, speed: FanSpeed) -> None:
        """Set the fan speed; only speeds the unit reports having are accepted."""
        if speed not in self.available_fan_speeds:
            raise UnsupportedValueError(
                f"fan speed {speed} is not available on this unit"
            )
        await self.control.write(
            "fan_speed", self.brand.code_for(self._fan_speed_codes, speed)
        )

    async def async_set_vane(self, position: VanePosition) -> None:
        """Set the vane position."""
        await self.control.write(
            "vane", self.brand.code_for(self.brand.vane_positions, position)
        )

    async def async_set_setpoint(self, value: float) -> None:
        """Set the target temperature, within the unit's current limits."""
        raw = self._raw(value)
        low = self.limits.setpoint_min
        high = self.limits.setpoint_max
        if low is None:
            low = self._raw(self.brand.setpoint_min)
        if high is None:
            high = self._raw(self.brand.setpoint_max)
        if not low <= raw <= high:
            raise UnsupportedValueError(
                f"setpoint {value} is outside {self.setpoint_min}..{self.setpoint_max}"
            )
        await self.control.write("setpoint", raw)

    # -- the rest of the single-unit surface -------------------------------

    @property
    def real_setpoint(self) -> float | None:
        """The setpoint the unit applies (register 23)."""
        return self._celsius(self.limits.real_setpoint)

    @property
    def external_temperature(self) -> float | None:
        """The external reference temperature last written (register 22)."""
        return self._celsius(self.limits.external_temperature)

    @property
    def outdoor_intake_temperature(self) -> float | None:
        """Outdoor intake temperature (register 60)."""
        return self._celsius(self.temperatures.outdoor_intake)

    @property
    def input_reference_temperature(self) -> float | None:
        """Input reference temperature (register 65)."""
        return self._celsius(self.temperatures.input_reference)

    @property
    def return_path_temperature(self) -> float | None:
        """Return path temperature (register 66)."""
        return self._celsius(self.temperatures.return_path)

    @property
    def detected_temperature_format(self) -> TemperatureFormat | None:
        """The format the raw setpoint implies, ``None`` while there is none."""
        return detect_temperature_format(self.control.setpoint)

    @property
    def alarm(self) -> bool | None:
        """Whether the unit reports an alarm condition."""
        return None if self._initialising else self.control.alarm

    @property
    def window_open(self) -> bool | None:
        """Whether the gateway considers a window open (register 31)."""
        return self.window.window_open

    @property
    def window_contact(self) -> bool | None:
        """The window contact state written to the gateway (register 6)."""
        return self.control.window_contact

    @property
    def window_timeout_minutes(self) -> int | None:
        """Minutes before an open window switches the unit off."""
        return self.control.window_timeout

    @property
    def gateway_disabled(self) -> bool | None:
        """Whether the gateway is disabled (register 7)."""
        raw = self.control.gateway_disabled
        return None if raw is None else raw is self._disabled_when_set

    @property
    def remote_control_disabled(self) -> bool | None:
        """Whether the wall remote controller is disabled (register 8)."""
        return self.control.remote_control_disabled

    @property
    def block_periodic_sendings(self) -> bool | None:
        """Whether unchanged commands are withheld from the unit (register 97)."""
        return self.diagnostics.block_periodic_sendings

    @property
    def is_master(self) -> bool | None:
        """Whether the gateway is the master on the XY bus (register 98)."""
        return self.diagnostics.is_master

    @property
    def control_lock(self) -> ControlLock | None:
        """The Center/Remote lock state (register 46)."""
        if self._initialising:
            return None
        return _lookup(CONTROL_LOCK_CODES, self.lock.control_lock)

    @property
    def operation_hours(self) -> int | None:
        """Hours the unit has been on."""
        return self.control.operation_hours

    @property
    def undervoltage_hours(self) -> int | None:
        """Hours of under-voltage counted by the gateway."""
        return self.status.undervoltage_hours

    @property
    def error_address(self) -> int | None:
        """The indoor unit number reporting the error (register 81)."""
        return self.status.error_address

    @property
    def max_fan_speeds(self) -> int | None:
        """How many fan speeds the unit has (register 21)."""
        return self.limits.max_fan_speeds

    @property
    def device_id(self) -> int | None:
        """The gateway's device id (register 49)."""
        return self.identity.device_id

    @property
    def software_version(self) -> str | None:
        """The gateway's software version register, as a decimal string."""
        raw = self.identity.software_version
        return None if raw is None else str(raw)

    async def async_set_external_temperature(self, value: float | None) -> None:
        """Feed the unit an external reference temperature; ``None`` withdraws it."""
        if value is None:
            await self.modbus_unit.write_register(
                Register.EXTERNAL_TEMPERATURE, INIT_VALUE
            )
            return
        await self.limits.write("external_temperature", self._raw(value))

    async def async_set_window_contact(self, open: bool) -> None:  # noqa: A002, FBT001
        """Tell the gateway whether a window is open."""
        await self.control.write("window_contact", open)

    async def async_set_window_timeout(self, minutes: int) -> None:
        """Set how long a window may stay open before the unit switches off."""
        await self.control.write("window_timeout", minutes)

    async def async_set_gateway_disabled(self, disabled: bool) -> None:  # noqa: FBT001
        """Disable or enable the gateway."""
        await self.control.write(
            "gateway_disabled", disabled is self._disabled_when_set
        )

    async def async_set_remote_control_disabled(self, disabled: bool) -> None:  # noqa: FBT001
        """Disable or enable the wall remote controller."""
        await self.control.write("remote_control_disabled", disabled)

    async def async_set_block_periodic_sendings(self, blocked: bool) -> None:  # noqa: FBT001
        """Withhold unchanged commands from the unit, or send them all."""
        self._require(Register.BLOCK_PERIODIC_SENDINGS)
        await self.diagnostics.write("block_periodic_sendings", blocked)

    async def async_set_master(self, master: bool) -> None:  # noqa: FBT001
        """Make the gateway master or slave on the bus of the unit."""
        self._require(Register.MASTER)
        await self.diagnostics.write("is_master", master)

    async def async_reset_error(self) -> None:
        """Acknowledge the unit's error (write-only register 45)."""
        self._require(Register.ERROR_RESET)
        await self.modbus_unit.write_register(Register.ERROR_RESET, 1)

    async def async_reset_gateway(self) -> None:
        """
        Reset the gateway (write-only register 99).

        An INMBSMHI001R000 restarts on the request and does not answer it, so
        a timeout here is the reset having been taken, not a failure.
        """
        self._require(Register.GATEWAY_RESET)
        with suppress(ModbusTimeoutError):
            await self.modbus_unit.write_register(Register.GATEWAY_RESET, 1)


def _lookup[T](mapping: Mapping[int, T], code: int | None) -> T | None:
    return None if code is None else mapping.get(code)
