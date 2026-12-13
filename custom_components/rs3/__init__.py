"""RS3 Stats integration for Home Assistant."""

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .api import RS3Client
from .const import CONF_PLAYER
from .coordinator import RS3ConfigEntry, RS3Coordinator


async def async_setup_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> bool:
    """Set up RS3 Stats for one player."""
    player = entry.data[CONF_PLAYER]
    session = async_create_clientsession(hass, cookie_jar=aiohttp.DummyCookieJar())
    client = RS3Client(session, player)
    coordinator = RS3Coordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    return True


async def async_unload_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> bool:
    """Unload a player."""
    return True
