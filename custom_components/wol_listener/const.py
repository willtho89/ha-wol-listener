"""Konstanten der WOL-Listener-Integration."""
from __future__ import annotations

DOMAIN = "wol_listener"

CONF_MAC = "mac_address"
CONF_PORT = "port"
CONF_SUPPRESS_SECONDS = "suppress_seconds"

DEFAULT_PORT = 9
DEFAULT_SUPPRESS_SECONDS = 120

EVENT_WOL_RECEIVED = "wol_packet_received"

# Magic Packet: 6x 0xFF + 16x MAC-Adresse = 102 Bytes;
# 108 Bytes sind gängig (mit Padding), kleiner Puffer für Varianz.
MAX_MESSAGE_SIZE = 110
