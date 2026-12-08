# Changelog

## 0.4.0 (unreleased)

- Eight more single-unit gateways are supported, from their manuals and
  against the mock backend only: Daikin (`INMBSDAI001R000`), Hitachi
  (`INMBSHIT001R000`), Panasonic (`INMBSPAN001R000`), Toshiba
  (`INMBSTOS001R000`), Samsung (`INMBSSAM001R000`), Hisense
  (`INMBSHIS001R000`), Mitsubishi Electric (`INMBSMIT001I000`) and LG
  (`INMBSLGE001R000`).
  `async_probe_gateway` now returns their `model`, where it used to name
  some of them as an `unsupported_brand`. Fujitsu (`0x0D00`) is now named as
  one.
- `FanSpeed` gains `MEDIUM_1` and `MEDIUM_2` (the "Mid-1" and "Mid-2" of a
  Mitsubishi Electric unit) and `SPEED_1` to `SPEED_7` (LG, whose manual
  numbers its speeds); `VanePosition` gains `AUTO`, `NO_SWING` and `SWIRL`.
- `available_fan_speeds` follows the unit's speed count (register 21) only
  on a brand whose manual maps the codes by count (MHI). On the others it
  returns every speed the manual lists.
- `BrandTable` gains `gateway_disabled_code`, the value of register 7 that
  means disabled: 1, except on Samsung, whose manual prints 0.
- The identity block is narrowed like the others: the switch value (register
  48) is not read on a gateway whose manual does not document it.
- A single-unit gateway only reads and writes the registers its brand's manual
  documents (`BrandTable.registers`). A reading the brand has no register for
  is `None`, its setter raises the new `UnsupportedFeatureError` (a kind of
  `UnsupportedValueError`), and the new `readings` and `settings` attributes
  of the device name the sub-systems that are polled. An MHI gateway is read
  exactly as before.
- The registers of a single-unit gateway have names: the new `Register` enum,
  whose values are the protocol addresses. `BrandTable.registers` is a set of
  them, written as the registers every brand documents plus the brand's own.
- `supported_features` of a single-unit gateway says which of the readings and
  commands that depend on the brand it has, as members of the new `Feature`
  enum, so a caller can leave out what the gateway lacks.
- `VanePosition` gains `POSITION_5`, `POSITION_6` and `POSITION_7`.
- `BrandTable` has `registers`, `setpoint_min` and `setpoint_max`, and its
  multi-unit maps are optional. The setpoint limits of a gateway that reports
  none now come from the brand instead of a fixed 16 to 30 °C.
- `detect_temperature_format` accepts setpoints up to 32 °C, 320 (x10 °C) and
  94 °F, which a Hitachi unit can report.
- Breaking: `single_unit.device.ALL`, `DEFAULT_SETPOINT_MIN` and
  `DEFAULT_SETPOINT_MAX` are gone.

## 0.3.2 (2026-11-26)

- `async_reset_gateway` of a single-unit gateway no longer raises when the
  gateway does not answer. An INMBSMHI001R000 restarts on the request without
  answering it, so the timeout was reported for a reset that worked. Other
  errors still propagate.

## 0.3.1 (2026-11-25)

Both fixes follow from reading an INMBSMHI001R000 while it initialises.

- `operation_hours` of a single-unit gateway no longer reads as `None` at
  exactly 32768 hours. The counter covers the whole register and keeps its
  value while the gateway initialises.
- While a single-unit gateway initialises, `power`, `mode`, `fan_speed`,
  `alarm` and `control_lock` are `None`. The gateway reads placeholders for
  them during those two minutes (off, auto, an alarm) that are not the state
  of the unit.

## 0.3.0 (2026-11-16)

- A single-unit gateway now follows the temperature format its DIP switches
  select: after each poll of the readings, `temperature_format` is set to the
  format detected from the setpoint register. The format passed to the
  constructor only serves until the gateway reports a setpoint, so a caller no
  longer has to compare `detected_temperature_format` itself.

## 0.2.0 (2026-11-10)

- `async_probe_gateway(unit)` identifies a gateway before a device is built
  for it: the model its device id belongs to, the brand of a documented
  gateway without a table, the temperature format and whether a vane position
  was reported. Only single-unit gateways are identified; a multi-unit
  gateway comes back with no model. A register the gateway does not have
  reads as absent; a busy or silent gateway raises so the caller can retry.

## 0.1.0 (2026-11-05)

- Single-unit gateways (`INMBSxxx001R000`): full register map, typed device,
  three temperature formats, brand auto-detection by device id.
- Multi-unit gateways (`INMBSxxx048O000`, `INMBSxxx128O000`): per-indoor-unit
  views and all-units commands, modelled from the manual (untested on hardware);
  units that come online later are discovered by re-probing empty blocks.
- Mitsubishi Heavy Industries brand table.
