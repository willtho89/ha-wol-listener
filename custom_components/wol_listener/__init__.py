"""WOL Listener: lauscht auf Wake-on-LAN-Magic-Packets per UDP."""
from __future__ import annotations

import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    CONF_MAC,
    CONF_PORT,
    CONF_SUPPRESS_SECONDS,
    DEFAULT_PORT,
    DEFAULT_SUPPRESS_SECONDS,
    DOMAIN,
    EVENT_WOL_RECEIVED,
    MAX_MESSAGE_SIZE,
)
from .parser import Suppressor, contains_target, mac_bytes

_LOGGER = logging.getLogger(__name__) 


class _WolProtocol(asyncio.DatagramProtocol):
    """UDP-Protokoll: prüft empfangene Datagramme auf Magic Packets."""

    def __init__(
        self,
        hass: HomeAssistant,
        mac: bytes,
        mac_hex: str,
        suppressor: Suppressor,
        port: int,
    ) -> None:
        self._hass = hass
        self._mac = mac
        self._mac_hex = mac_hex
        self._suppressor = suppressor
        self._port = port

    def datagram_received(self, data: bytes, addr: object) -> None:
        if len(data) > MAX_MESSAGE_SIZE and not contains_target(data, self._mac):
            return
        if not contains_target(data, self._mac):
            return
        if not self._suppressor.allow(self._mac_hex):
            return
        _LOGGER.debug("WOL-Magic-Packet für %s von %s", self._mac_hex, addr)
        self._hass.bus.async_fire(
            EVENT_WOL_RECEIVED,
            {"mac_address": self._mac_hex, "port": self._port, "source": str(addr)},
        )

    def error_received(self, exc: Exception) -> None:  # pragma: no cover
        _LOGGER.warning("WOL-Listener UDP-Fehler: %s", exc)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Richtet den UDP-Listener eines Config Entries ein."""
    mac_hex = entry.data[CONF_MAC]
    port = entry.data.get(CONF_PORT, DEFAULT_PORT)
    suppress = entry.data.get(CONF_SUPPRESS_SECONDS, DEFAULT_SUPPRESS_SECONDS)
    target = mac_bytes(mac_hex)

    protocol_factory = lambda: _WolProtocol(  # noqa: E731
        hass, target, mac_hex, Suppressor(suppress), port
    )
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(
        protocol_factory,
        local_addr=("0.0.0.0", port),
        allow_broadcast=True,
    )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = transport
    _LOGGER.info("WOL Listener lauscht auf Port %s für %s", port, mac_hex)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Schliesst den UDP-Listener sauber."""
    transport = hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    if transport is not None:
        transport.close()
    return True
