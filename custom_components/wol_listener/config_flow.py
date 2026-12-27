"""Set up WOL Listener through the Home Assistant UI."""
from __future__ import annotations

import probatio

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import (
    CONF_MAC,
    CONF_PORT,
    CONF_SUPPRESS_SECONDS,
    DEFAULT_PORT,
    DEFAULT_SUPPRESS_SECONDS,
    DOMAIN,
)
from .parser import mac_bytes


class WolListenerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Configure the target MAC, UDP port and suppression interval."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            mac_hex = user_input[CONF_MAC].strip().lower()
            port = int(user_input[CONF_PORT])
            suppress = int(user_input[CONF_SUPPRESS_SECONDS])
            try:
                mac_bytes(mac_hex)
            except ValueError:
                errors["base"] = "invalid_mac"
            else:
                await self.async_set_unique_id(f"{mac_hex}:{port}")
                self._abort_if_unique_id_configured(
                    updates={
                        CONF_MAC: mac_hex,
                        CONF_PORT: port,
                        CONF_SUPPRESS_SECONDS: suppress,
                    }
                )
                return self.async_create_entry(
                    title=f"WOL {mac_hex}",
                    data={
                        CONF_MAC: mac_hex,
                        CONF_PORT: port,
                        CONF_SUPPRESS_SECONDS: suppress,
                    },
                )

        schema = probatio.Schema(
            {
                probatio.Required(CONF_MAC): str,
                probatio.Required(CONF_PORT, default=DEFAULT_PORT): probatio.All(
                    probatio.Coerce(int), probatio.Range(min=1, max=65535)
                ),
                probatio.Required(
                    CONF_SUPPRESS_SECONDS, default=DEFAULT_SUPPRESS_SECONDS
                ): probatio.All(probatio.Coerce(int), probatio.Range(min=0)),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=schema, errors=errors
        )
