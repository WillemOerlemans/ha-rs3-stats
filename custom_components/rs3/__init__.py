"""RS3 Stats integration for Home Assistant."""

from datetime import datetime
from typing import Any

import aiohttp
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store

from .api import RS3Client
from .calc import SKILLS
from .const import CONF_PLAYER, STORAGE_VERSION, entity_id_for, storage_key
from .coordinator import RS3ConfigEntry, RS3Coordinator

SKILL_NAMES = dict(SKILLS)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.EVENT,
    Platform.IMAGE,
    Platform.BUTTON,
]


def _new_entity_id(entry: RS3ConfigEntry, reg_entry: er.RegistryEntry) -> str:
    """Return the fixed entity ID for an existing entity."""
    key = reg_entry.unique_id.removeprefix(f'{entry.entry_id}_')
    skill = key.removesuffix('_xp')
    if key.endswith('_xp') and skill in SKILL_NAMES:
        key = SKILL_NAMES[skill]
    return entity_id_for(reg_entry.domain, entry.title, key)


async def async_migrate_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> bool:
    """Migrate an old config entry."""
    if entry.version == 1 and entry.minor_version < 2:
        registry = er.async_get(hass)

        @callback
        def _migrate(reg_entry: er.RegistryEntry) -> dict[str, Any] | None:
            new_id = _new_entity_id(entry, reg_entry)
            if new_id == reg_entry.entity_id:
                return None
            if registry.async_get(new_id) is not None:
                return None
            return {'new_entity_id': new_id}

        await er.async_migrate_entries(hass, entry.entry_id, _migrate)
        hass.config_entries.async_update_entry(entry, minor_version=2)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: RS3ConfigEntry) -> bool:
    """Set up RS3 Stats for one player."""
    player = entry.data[CONF_PLAYER]
    session = async_create_clientsession(hass, cookie_jar=aiohttp.DummyCookieJar())
    client = RS3Client(session, player)
    coordinator = RS3Coordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    async def _midnight_refresh(now: datetime) -> None:
        """Start the new day right after midnight."""
        await coordinator.async_request_refresh()

    entry.async_on_unload(
        async_track_time_change(hass, _midnight_refresh, hour=0, minute=0, second=1)
    )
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
