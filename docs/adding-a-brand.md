# Adding a brand

The Intesis INMBS single-unit gateways (`INMBSxxx001R000`) share the layout of
one register map. What differs per AC brand is data: which of those registers
the manual documents, the mode, fan speed and vane code maps, the setpoint
range, the error table, and the device id reported in register 49. The
multi-unit gateways (`INMBSxxxXXXO000`) work the same way with their own code
maps.

To add a brand:

1. Get the brand's single-unit manual from HMS. The URL follows the pattern
   `https://www.hms-networks.com/docs/default-source/products/intesis/manuals-and-guides---manuals/user-manual-inmbs<brand>001r000.pdf`
   (`dai`, `pan`, `tos`, `lge`, `hit`, `sam`, ...). `pdftotext -layout` extracts it.
2. Copy `intesis_gw_modbus/brands/mhi.py` to `intesis_gw_modbus/brands/<key>.py`.
   Fill in `key`, `name`, `device_id` (register 49, "Device ID" in the manual's
   register table), the three single-unit code maps (registers 1, 2 and 3),
   `registers` (every protocol address in the manual's register tables,
   write-only ones included, as `Register` members: `COMMON_REGISTERS` plus
   the brand's own; check that the manual gives each shared address the
   meaning `intesis_gw_modbus/registers.py` quotes, and add a member for an
   address no other brand has), `setpoint_min` and `setpoint_max` (the range the
   manual gives for register 4), the three multi-unit code maps if the brand
   has a multi-unit gateway (block offsets 2, 4 and 6; leave them out
   otherwise), and the error table from the manual's "Error Codes" section,
   transcribed verbatim.
3. Register the table in `BRANDS` (`intesis_gw_modbus/brands/__init__.py`) and
   add the brand's part numbers to `MODELS` (`intesis_gw_modbus/models.py`).
   Remove the device id from `KNOWN_DEVICE_IDS` if it was listed there.
4. Run `pytest`. The round-trip test over `BRANDS` picks the new table up on its
   own; add a test for the error table's size and a couple of rows, like
   `test_mhi_error_table`.
5. Mention the gateway in the README's supported devices table.

The device reads and writes only the addresses in `registers`: a reading whose
register the brand lacks is `None`, and its setter raises
`UnsupportedFeatureError`. A register the manual documents at an address the
library has no field for (a second vane, for instance) needs a field in
`single_unit/components.py`, and a value outside the enums needs a new member.
The Home Assistant integration has to leave out the entities of a reading the
brand has no register for.
