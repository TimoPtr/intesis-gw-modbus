# Copyright (c) 2026 Timothy (TimoPtr)
"""The names of the single-unit registers and which brand documents which."""

from intesis_gw_modbus import Register
from intesis_gw_modbus.brands import BRANDS
from intesis_gw_modbus.brands.daikin import DAIKIN
from intesis_gw_modbus.brands.hitachi import HITACHI
from intesis_gw_modbus.brands.mhi import MHI
from intesis_gw_modbus.registers import COMMON_REGISTERS
from intesis_gw_modbus.single_unit.components import (
    Control,
    Diagnostics,
    Identity,
    Limits,
    Lock,
    Status,
    Temperatures,
    Window,
)

SHARED = {*range(12), 13, 14, 15, 21, 22, 23, 49, 50}


def test_mhi_documents_these_addresses() -> None:
    # Single-unit manual r6.4 section 4.2
    assert MHI.registers == SHARED | {
        *(24, 25, 31, 45, 46, 48, 55, 60, 65, 66, 81, 97, 98, 99)
    }


def test_daikin_documents_these_addresses() -> None:
    # Manual v1.0.1 section 5.2
    assert DAIKIN.registers == SHARED | {26, 48, 55, 81, 97}


def test_hitachi_documents_these_addresses() -> None:
    # Manual v1.6 sections 4.2.1 and 4.2.2
    assert HITACHI.registers == SHARED | {24, 25, 31, 34, 45, 48, 66, 81, 98, 99}


def test_common_registers_are_what_every_brand_documents() -> None:
    assert SHARED == COMMON_REGISTERS
    assert (
        frozenset.intersection(*(brand.registers for brand in BRANDS.values()))
        == COMMON_REGISTERS
    )


def test_a_register_is_its_protocol_address() -> None:
    assert Register.POWER.value == 0
    assert Register.GATEWAY_RESET.value == 99
    assert f"register {Register.ERROR_RESET}" == "register 45"


def test_no_two_names_share_an_address() -> None:
    """A second meaning for an address must fail loudly, not become an alias."""
    assert len(Register.__members__) == len(Register)


def test_brands_only_name_known_registers() -> None:
    for brand in BRANDS.values():
        assert all(isinstance(register, Register) for register in brand.registers)


def test_every_declared_field_has_a_named_register() -> None:
    addresses = {
        declared.address
        for component in (
            Control,
            Diagnostics,
            Identity,
            Limits,
            Lock,
            Status,
            Temperatures,
            Window,
        )
        for declared in component.declared_fields.values()
    }
    assert addresses <= set(Register)
