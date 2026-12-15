"""RS3 Stats integration for Home Assistant."""

from typing import Any

import aiohttp
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.storage import Store

from .api import RS3Client
from .const import CONF_PLAYER, STORAGE_VERSION, storage_key
from .coordinator import RS3ConfigEntry, RS3Coordinator

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.EVENT,
    Platform.IMAGE,
    Platform.BUTTON,
]


async def async_setup_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> bool:
    """Set up RS3 Stats for one player."""
    player = entry.data[CONF_PLAYER]
    session = async_create_clientsession(hass, cookie_jar=aiohttp.DummyCookieJar())
    client = RS3Client(session, player)
    coordinator = RS3Coordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> bool:
    """Unload a player."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> None:
    """Remove the saved data when the player is removed."""
    store: Store[dict[str, Any]] = Store(
        hass, STORAGE_VERSION, storage_key(entry.entry_id)
    )
    await store.async_remove()
