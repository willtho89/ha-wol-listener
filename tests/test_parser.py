"""Tests für die reinen Parser- und Unterdrückungs-Helfer."""
from __future__ import annotations

import importlib.util
from pathlib import Path

# Load the pure helper without running the Home Assistant integration's __init__.
_PATH = Path(__file__).resolve().parents[1] / "custom_components" / "wol_listener" / "parser.py"
_SPEC = importlib.util.spec_from_file_location("wol_listener_parser", _PATH)
assert _SPEC is not None and _SPEC.loader is not None
_parser = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_parser)

Suppressor = _parser.Suppressor
contains_target = _parser.contains_target
mac_bytes = _parser.mac_bytes

MAC = "aa:bb:cc:dd:ee:ff"
TARGET = mac_bytes(MAC)


def _packet(mac: bytes = TARGET, *, prefix: bytes = b"", suffix: bytes = b"" ) -> bytes:
    return prefix + b"\xff" * 6 + mac * 16 + suffix


def test_mac_bytes_valid():
    assert mac_bytes("AA:BB:CC:DD:EE:FF") == bytes.fromhex("aabbccddeeff")
    assert mac_bytes("aa-bb-cc-dd-ee-ff") == bytes.fromhex("aabbccddeeff")


def test_mac_bytes_invalid():
    for bad in ("aabbccddeeff", "aa:bb:cc:dd:ee", "aa:bb:cc:dd:ee:ff:00", "zz:bb:cc:dd:ee:ff"):
        try:
            mac_bytes(bad)
        except ValueError:
            continue
        raise AssertionError(f"{bad!r} sollte fehlschlagen")


def test_contains_target_exact():
    assert contains_target(_packet(), TARGET)


def test_contains_target_with_padding():
    assert contains_target(_packet(suffix=b"\x00" * 6), TARGET)


def test_contains_target_with_prefix():
    assert contains_target(_packet(prefix=b"\xff\x00"), TARGET)


def test_not_target_wrong_mac():
    assert not contains_target(_packet(mac=mac_bytes("11:22:33:44:55:66")), TARGET)


def test_not_too_short():
    assert not contains_target(_packet()[:-1], TARGET)


def test_empty_target_never_matches():
    assert not contains_target(_packet(), b"")


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_suppressor_blocks_repeats_within_window():
    clock = _Clock()
    s = Suppressor(120, clock)
    assert s.allow("a")
    clock.now = 6
    assert not s.allow("a")  # Punktquelle sendet alle 6 s
    clock.now = 119.9
    assert not s.allow("a")


def test_suppressor_allows_after_window():
    clock = _Clock()
    s = Suppressor(120, clock)
    assert s.allow("a")
    clock.now = 120
    assert s.allow("a")


def test_suppressor_keys_are_independent():
    clock = _Clock()
    s = Suppressor(120, clock)
    assert s.allow("a")
    assert s.allow("b")


def test_suppressor_zero_always_allows():
    clock = _Clock()
    s = Suppressor(0, clock)
    assert s.allow("a")
    clock.now = 1
    assert s.allow("a")


def test_mac_octet_out_of_range():
    import pytest

    for octet in ("100", "fff"):
        with pytest.raises(ValueError):
            mac_bytes(f"aa:bb:cc:dd:ee:{octet}")


def test_corrupt_sync_and_final_byte():
    packet = _packet()
    for index in (0, 5, 6, 101):
        damaged = bytearray(packet)
        damaged[index] ^= 1
        assert not contains_target(bytes(damaged), TARGET)


def test_rejected_repeat_does_not_extend_window():
    clock = _Clock()
    suppress = Suppressor(120, clock)
    assert suppress.allow(MAC)
    clock.now = 119.99
    assert not suppress.allow(MAC)
    clock.now = 120
    assert suppress.allow(MAC)
