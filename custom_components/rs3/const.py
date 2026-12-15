"""Constants for the RS3 Stats integration."""

from homeassistant.util import slugify as ha_slugify

DOMAIN = 'rs3'
CONF_PLAYER = 'player'
STORAGE_VERSION = 1


def storage_key(entry_id: str) -> str:
    """Return the Store key for one player."""
    return f'{DOMAIN}.{entry_id}'


def entity_id_for(platform: str, player: str, key: str) -> str:
    """Return a fixed, language independent entity ID."""
    return f'{platform}.{ha_slugify(player)}_{ha_slugify(key)}'
