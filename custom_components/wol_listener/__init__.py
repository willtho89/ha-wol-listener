"""Listen for Wake-on-LAN magic packets over UDP."""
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
    EVENT_WOL_RECEIVED,
)
from .parser import Suppressor, contains_target, mac_bytes

_LOGGER = logging.getLogger(__name__)
type WolConfigEntry = ConfigEntry[asyncio.DatagramTransport | None]


class _WolProtocol(asyncio.DatagramProtocol):
    """Check incoming datagrams for matching magic packets."""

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
        if not contains_target(data, self._mac):
            return
        if not self._suppressor.allow(self._mac_hex):
            return
        _LOGGER.debug("Magic packet for %s from %s", self._mac_hex, addr)
        self._hass.bus.async_fire(
            EVENT_WOL_RECEIVED,
            {"mac_address": self._mac_hex, "port": self._port, "source": str(addr)},
        )

    def error_received(self, exc: Exception) -> None:
        _LOGGER.warning("WOL Listener UDP error: %s", exc)


async def async_setup_entry(hass: HomeAssistant, entry: WolConfigEntry) -> bool:
    """Start the UDP listener for a config entry."""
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
    entry.runtime_data = transport
    _LOGGER.info("Listening on UDP port %s for %s", port, mac_hex)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: WolConfigEntry) -> bool:
    """Close the UDP listener."""
    transport = entry.runtime_data
    if transport is not None:
        transport.close()
        entry.runtime_data = None
    return True
