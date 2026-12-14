"""Constants for the RS3 Stats integration."""

DOMAIN = 'rs3'
CONF_PLAYER = 'player'
STORAGE_VERSION = 1


def storage_key(entry_id: str) -> str:
    """Return the Store key for one player."""
    return f'{DOMAIN}.{entry_id}'
