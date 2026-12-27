"""Constants for WOL Listener."""
from __future__ import annotations

DOMAIN = "wol_listener"

CONF_MAC = "mac_address"
CONF_PORT = "port"
CONF_SUPPRESS_SECONDS = "suppress_seconds"

DEFAULT_PORT = 9
DEFAULT_SUPPRESS_SECONDS = 120

EVENT_WOL_RECEIVED = "wol_packet_received"

# A magic packet is 102 bytes before optional padding.
MAX_MESSAGE_SIZE = 110
