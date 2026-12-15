"""Avatar image for RS3 Stats."""

from urllib.parse import quote

from homeassistant.components.image import ImageEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import CONF_PLAYER, entity_id_for
from .coordinator import RS3ConfigEntry
from .sensor import _device_info

AVATAR_URL = 'https://secure.runescape.com/m=avatar-rs/{}/chat.png'


class RS3Avatar(ImageEntity):
    """The chat head of the player."""

    _attr_has_entity_name = True
    _attr_translation_key = 'avatar'

    def __init__(self, hass: HomeAssistant, entry: RS3ConfigEntry) -> None:
        """Initialize the image."""
        super().__init__(hass)
        self._attr_unique_id = f'{entry.entry_id}_avatar'
        self.entity_id = entity_id_for('image', entry.title, 'avatar')
        self._attr_device_info = _device_info(entry.runtime_data)
        self._attr_image_url = AVATAR_URL.format(quote(entry.data[CONF_PLAYER]))
        self._attr_image_last_updated = dt_util.utcnow()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RS3ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the RS3 avatar entity."""
    async_add_entities([RS3Avatar(hass, entry)])
