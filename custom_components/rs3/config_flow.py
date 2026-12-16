"""Config flow for RS3 Stats."""

from typing import Any

import aiohttp
import probatio as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .api import PlayerNotFound, RS3Client, RS3Error
from .const import CONF_PLAYER, DOMAIN

STEP_USER_SCHEMA = vol.Schema({vol.Required(CONF_PLAYER): str})


class RS3ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask for a RuneScape 3 player name."""

    VERSION = 1
    MINOR_VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the form the user sees after clicking Add integration."""
        errors: dict[str, str] = {}
        if user_input is not None:
            player = user_input[CONF_PLAYER].strip()
            await self.async_set_unique_id(player.lower())
            self._abort_if_unique_id_configured()

            session = async_create_clientsession(
                self.hass, cookie_jar=aiohttp.DummyCookieJar()
            )
            client = RS3Client(session, player)
            try:
                await client.async_get_player_data()
            except PlayerNotFound:
                errors['base'] = 'player_not_found'
            except RS3Error:
                errors['base'] = 'cannot_connect'
            else:
                return self.async_create_entry(title=player, data={CONF_PLAYER: player})

        return self.async_show_form(
            step_id='user', data_schema=STEP_USER_SCHEMA, errors=errors
        )
