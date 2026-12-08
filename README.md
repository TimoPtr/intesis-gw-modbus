# intesis-gw-modbus

Python library for [Intesis](https://www.intesis.com) INMBS Modbus gateways, the
boxes that put an air conditioner's indoor unit on a Modbus RTU or TCP bus.
Built on [modbus-connection](https://pypi.org/project/modbus-connection/): the
library models the registers and takes a `ModbusUnit`; it never opens a link.

This is an independent, community project. It is not affiliated with,
endorsed by or supported by HMS Networks, Intesis or any air-conditioner
manufacturer; Intesis and the gateway part numbers are their trademarks and are
used only to identify the hardware. The register maps come from the public user
manuals.

This library was built with the help of [Claude](https://claude.ai) (Anthropic).

## Supported gateways

| Gateway | Family | Status |
|---|---|---|
| INMBSMHI001R000 (Mitsubishi Heavy Industries, RTU) | single-unit | modelled from the manual (r6.4), verified against the mock backend |
| INMBSMHI048O000 / INMBSMHI128O000 (MHI, RTU or TCP) | multi-unit | modelled from the manual (r1.0), verified against the mock backend only |
| INMBSDAI001R000 (Daikin VRV and Sky Air, RTU) | single-unit | modelled from the manual (v1.0.1), verified against the mock backend only |
| INMBSHIT001R000 (Hitachi, RTU) | single-unit | modelled from the manual (v1.6), verified against the mock backend only |
| INMBSPAN001R000 (Panasonic ECOi, ECOg and PACi, RTU) | single-unit | modelled from the manual (v2.8), verified against the mock backend only |
| INMBSTOS001R000 (Toshiba VRF and Digital, RTU) | single-unit | modelled from the manual (r2.9), verified against the mock backend only |
| INMBSSAM001R000 (Samsung NASA, RTU) | single-unit | modelled from the manual (v1.5), verified against the mock backend only |
| INMBSHIS001R000 (Hisense VRF, RTU) | single-unit | modelled from the manual (v1.6), verified against the mock backend only |
| INMBSMIT001I000 (Mitsubishi Electric, RTU) | single-unit | modelled from the manual (r2.8), verified against the mock backend only |
| INMBSLGE001R000 (LG VRF, RTU) | single-unit | modelled from the manual (v1.9), verified against the mock backend only |

The single-unit gateways of the other brands share the layout of the register
map, but each brand's manual documents its own subset of it, with its own code
and error tables: see [docs/adding-a-brand.md](docs/adding-a-brand.md). Two
documented gateways have no table:

- Fujitsu (`0x0D00`): the INMBSFGL001R000 and the INMBSFGL001I000 report the
  same device id and document different registers, so the id does not say
  which map to read.
- Midea (INMBSMID001I000): its manual documents no device id register, so the
  gateway cannot be identified.

What a brand's manual does not document is not read or written. On a Daikin
gateway that leaves out the setpoint limits, the open-window status, the
control lock, the extra temperatures, the bus role and both resets; on a
Hitachi gateway the control lock, the undervoltage counter, the outdoor intake
and input reference temperatures and the periodic sendings switch. Those
readings are `None`, the sub-systems that hold nothing else are missing from
`readings` and `settings`, and the setters raise `UnsupportedFeatureError`, a
kind of `UnsupportedValueError`.
`supported_features` lists what a gateway does have, as `Feature` members.

Registers a manual documents that the library has no field for are named in
`Register` but not read: the left/right vane (26, or the pulse at 34), the
filter status and reset, the indoor unit count, the Panasonic auto mode and
demand rate registers, and the Panasonic registers above 1000. The ambient
temperature (register 5) can be written on a Panasonic or Toshiba gateway;
the library only reads it. A Toshiba, Samsung or Mitsubishi Electric gateway
has no switch value register.

The manuals of the brands other than MHI were read against what the library
assumes (December 2026). They agree on the serial link, the function codes,
the mode codes, the temperature formats, the 0x8000 initialisation value and
error code 65535. What they leave open, or say differently:

- None gives an initialisation period or the error code 65532 an
  INMBSMHI001R000 shows meanwhile, so on those gateways nothing is withheld
  after a reset beyond the temperatures that read 0x8000.
- Only the MHI manual ties the fan speed codes to the number of speeds
  (register 21). The other tables keep every code the manual lists; LG's
  manual numbers its speeds 1 to 7 without naming them (`SPEED_1` to
  `SPEED_7`). On a Mitsubishi Electric gateway a DIP switch sets the number
  of speeds.
- The Samsung manual (v1.5) prints register 7 the other way round ("0:
  Gateway disabled (Default)"). The library follows it
  (`BrandTable.gateway_disabled_code`); see the checks below.
- The periodic sendings switch (register 97) needs a minimum firmware on
  every brand (MHI 0.14, Daikin 1.5, Panasonic and Toshiba 2.3, Samsung 0.3,
  Mitsubishi Electric 2.1, LG 1.7). What an older gateway answers is not
  documented.
- A Panasonic or Toshiba gateway applies the external temperature (register
  22) directly instead of shifting the setpoint.
- The Daikin manual limits a read to 50 registers and the Samsung one to
  100; the library's largest read is 12.

### To check on a real gateway

> [!WARNING]
> Only the INMBSMHI001R000 has been run against hardware. Every other brand
> is modelled from its manual alone, and the points below are open until
> someone with the gateway checks them. If you own one, please open an issue
> with what you see.

- **Samsung, gateway disablement (register 7).** The manual prints "0:
  Gateway disabled (Default)" and "1: Gateway enabled", the reverse of every
  other brand. The library follows the manual, so on Samsung 0 reads as
  disabled. If that is a misprint, a gateway that works normally shows as
  disabled, and `async_set_gateway_disabled` does the opposite of what it is
  asked. To check: read register 7 on a gateway that works normally. The
  manual says it holds 1; if it holds 0, the manual is wrong and the library
  must treat Samsung like the others.
- **Fan speeds.** Three things the manuals do not settle:
  - Which codes a unit with fewer speeds accepts. Only the MHI manual ties
    the codes of register 2 to the number of speeds in register 21; for the
    other brands `available_fan_speeds` offers every code the manual lists,
    so a speed the unit lacks may be offered. To check: compare register 21
    with the speeds the unit takes, and note what register 2 reads back
    after writing one it does not have.
  - What LG's seven speeds are. The manual numbers them ("1..7: Pos. 1 ..
    Pos. 7") without naming them, hence `SPEED_1` to `SPEED_7`. To check:
    which remote-controller speed each number selects, and how many a unit
    has.
  - The names chosen for extra speeds: "Super-high" (Hitachi, Hisense, code
    4) is `POWERFUL`, and Mitsubishi Electric's "Mid-1" and "Mid-2" are
    `MEDIUM_1` and `MEDIUM_2`. On a Mitsubishi Electric gateway a DIP switch
    (SW1) sets the number of speeds and whether auto exists.
- **Start-up.** Whether the gateway shows an error code and placeholder
  state (off, auto, an alarm) while it initialises, as an INMBSMHI001R000
  does with 65532 for two minutes.
- **Periodic sendings (register 97) on old firmware.** Whether a gateway
  below the firmware its manual names refuses the read.

### Single-unit gateways (INMBSxxx001R000)

One gateway per indoor unit, Modbus RTU only, configured with DIP switches.
The facts below come from the INMBSMHI001R000 manual; the other brands'
single-unit gateways are documented the same way but have not been checked.

- EIA-485, 8N2 by default (8N1 is auto-detected), 9600 baud and slave
  address 1 out of the box. SW3 sets the address and, with SW4, the baud rate
  (2400 to 115200); SW4 also sets the temperature format (x1 °C, x10 °C or °F)
  and switches in the on-board 120 Ω termination. Every DIP change needs a
  power cycle.
- SW1 sets the gateway's role on the air conditioner's XY bus: slave by
  default, which needs an MHI wired remote controller acting as master, or
  master, with any remote controller set as slave. Register 98 exposes the
  same role (`is_master`, `async_set_master`); the manual does not say which
  wins after a power cycle. As master the external temperature reference is
  applied directly; as slave the gateway shifts the setpoint to compensate.
- Function codes 3, 4, 6 and 16, with 16 limited to one register per request.
  A block read must not touch an undefined address, so the library reads the
  documented blocks only, one request each.
- Read off an INMBSMHI001R000 (software version 16, XY bus master): for the
  two minutes after a reset the error code is 65532 and only the temperature
  registers hold 0x8000. Power, mode and fan speed read 0, the alarm reads 1,
  and the operation hours keep their value. The library therefore returns
  `None` for power, mode, fan speed, alarm and control lock while the gateway
  initialises. The reset through register 99 was not answered, so
  `async_reset_gateway` treats a timeout as the reset having been taken.

### Multi-unit gateways (INMBSxxx048O000 / INMBSxxx128O000)

One gateway for a whole MHI Superlink bus, configured with Intesis' LinkBoxMB
Windows tool rather than switches.

- Modbus TCP (port 502 by default) and/or Modbus RTU over EIA-485 or EIA-232
  (1200 to 38400 baud, parity selectable; the slave address is set in the tool).
- Function codes 3, 4 and 6 only. Each indoor unit owns a 20-register block
  and a poll of a range must stay inside valid addresses.

### Timing

The library asks for a 3 s request timeout on both families and a 20 ms gap
between requests on the single-unit gateway. These are conservative values
derived from the bus parameters, not measured; both live in the device
classes.

## Home Assistant

A core Home Assistant integration (`intesis_modbus`) built on this library is
in progress.

## Installation

```bash
pip install intesis-gw-modbus
```

Requires Python 3.12+ and `modbus-connection`.

## Usage

```python
import asyncio

from modbus_connection import ModbusSerialParams
from modbus_connection.tmodbus import ModbusConnection

from intesis_gw_modbus import (
    MODELS,
    FanSpeed,
    IntesisSingleUnitGateway,
    TemperatureFormat,
)


async def main() -> None:
    connection = ModbusConnection(
        ModbusSerialParams(device="/dev/ttyUSB0", baudrate=9600, stopbits=2)
    )
    try:
        unit = connection.for_unit(1)
        gateway = IntesisSingleUnitGateway(
            unit,
            brand=MODELS["INMBSMHI001R000"].brand,
            temperature_format=TemperatureFormat.DECICELSIUS,
        )
        report = await gateway.async_update()
        print(
            report.updated, gateway.mode, gateway.setpoint, gateway.current_temperature
        )
        await gateway.async_set_fan_speed(FanSpeed.HIGH)
        await gateway.async_set_setpoint(22.5)
    finally:
        await connection.close()


asyncio.run(main())
```

Every temperature the library returns or accepts is in degrees Celsius,
whatever the gateway's DIP-switch format. `detect_temperature_format(raw)`
infers the format from a raw setpoint register when it is not known. A
single-unit device applies the detected format after every poll, so the
`temperature_format` you construct it with only serves until the gateway
reports a setpoint, and a DIP-switch change is picked up by itself.

`async_probe_gateway(unit)` identifies a gateway before you build a device for
it. The returned `GatewayProbe` holds the single-unit `model` its device id
belongs to, the `unsupported_brand` of a documented gateway that has no table
yet, the detected `temperature_format`, and `vane_reported`, a hint that the
unit has a vane. Only single-unit gateways can be identified this way: a
multi-unit gateway keeps indoor unit readings at the same addresses, so it
comes back with no `model` and nothing else is read from it.

A multi-unit gateway is `IntesisMultiUnitGateway(unit, brand=..., unit_count=48)`;
after the first `async_update()` its `indoor_units` dict holds one
`IndoorUnitView` per unit the gateway talks to. Each unit's block is read on
its own, so one block failing only marks that unit not `present`. Each later
update re-probes the next 8 empty blocks, so a unit that comes online afterwards
joins the dict within a few polls; a unit that drops out stays listed with
`present` false.

## Development

```bash
pip install -e ".[dev]"
pytest            # 100 % coverage is enforced
mypy intesis_gw_modbus tests/
ruff check . && ruff format --check .
```

Everything runs against the `modbus-connection` mock backend; no hardware is
needed.

## Releasing

Publishing a GitHub release tagged `vX.Y.Z` builds the package from that tag
(the version comes from `setuptools-scm`) and publishes it to PyPI through
trusted publishing.

## License

Apache-2.0.
