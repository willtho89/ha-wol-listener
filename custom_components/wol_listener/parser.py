"""Reine Hilfsfunktionen: Magic-Packet-Prüfung und Zeit-Unterdrückung.

Bewusst ohne Home-Assistant-Abhängigkeiten, damit sie sich isolated testen lassen.
"""
from __future__ import annotations

from time import monotonic
from typing import Callable

MAGIC = b"\xff" * 6
MAGIC_LEN = len(MAGIC)
MAC_LEN = 6
MIN_PACKET_LEN = MAGIC_LEN + MAC_LEN * 16  # 102 Bytes


def mac_bytes(mac_address: str) -> bytes:
    """Wandelt 'AA:BB:CC:DD:EE:FF' (auch '-' oder Grossbuchstaben) in Bytes um."""
    parts = mac_address.strip().replace("-", ":").split(":")
    if len(parts) != MAC_LEN:
        raise ValueError(f"ungültige MAC-Adresse: {mac_address!r}")
    values = [int(p, 16) for p in parts]
    if any(v < 0 or v > 0xFF for v in values):
        raise ValueError(f"ungültige MAC-Adresse: {mac_address!r}")
    return bytes(values)


def contains_target(data: bytes, target: bytes) -> bool:
    """True, wenn `data` ein Magic Packet für `target` enthält.

    Erlaubt das Packet an beliebiger Position im Datagramm zu stehen
    (z. B. vorangestellte 0xFF-Bytes) und Toleranz gegenüber Padding.
    """
    if not target:
        return False
    chunk = target * 16
    need = MAGIC_LEN + len(chunk)
    if len(data) < need:
        return False
    for i in range(len(data) - need + 1):
        if (
            data[i : i + MAGIC_LEN] == MAGIC
            and data[i + MAGIC_LEN : i + need] == chunk
        ):
            return True
    return False


class Suppressor:
    """Unterdrückt wiederkehrende Schlüssel innerhalb eines Zeitfensters.

    Wenig hilfreich bei Punktquellen (z. B. JetKVM sendet alle 6 s bis ~90 s);
    Standard: 120 s。
    """

    def __init__(
        self, seconds: float, clock: Callable[[], float] = monotonic
    ) -> None:
        self.seconds = seconds
        self._clock = clock
        self._last: dict[object, float] = {}

    def allow(self, key: object) -> bool:
        """True, wenn das Event jetzt gefeuert werden darf."""
        if self.seconds <= 0:
            self._last.pop(key, None)
            return True
        now = self._clock()
        last = self._last.get(key)
        if last is not None and now - last < self.seconds:
            return False
        self._last[key] = now
        return True
