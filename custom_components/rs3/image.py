"""Avatar image for RS3 Stats."""

from datetime import timedelta
from urllib.parse import quote

from homeassistant.components.image import ImageEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import CONF_PLAYER, entity_id_for
from .coordinator import RS3ConfigEntry, RS3Coordinator
from .sensor import _device_info

AVATAR_URL = 'https://secure.runescape.com/m=avatar-rs/{}/chat.png'


class RS3Avatar(CoordinatorEntity[RS3Coordinator], ImageEntity):
    """The chat head of the player."""

    _attr_has_entity_name = True
    _attr_translation_key = 'avatar'

    def __init__(self, coordinator: RS3Coordinator) -> None:
        """Initialize the image."""
        super().__init__(coordinator)  # CoordinatorEntity
        ImageEntity.__init__(self, coordinator.hass)
        entry = coordinator.config_entry
        self._attr_unique_id = f'{entry.entry_id}_avatar'
        self.entity_id = entity_id_for('image', entry.title, 'avatar')
        self._attr_device_info = _device_info(coordinator)
        self._attr_image_url = AVATAR_URL.format(quote(entry.data[CONF_PLAYER]))
        self._attr_image_last_updated = dt_util.utcnow()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Fetch the avatar again once a day."""
        now = dt_util.utcnow()
        last = self._attr_image_last_updated
        if last is None or now - last > timedelta(hours=24):
            self._attr_image_last_updated = now
            self._cached_image = None
        super()._handle_coordinator_update()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RS3ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the RS3 avatar entity."""
    coordinator: RS3Coordinator = entry.runtime_data
    async_add_entities([RS3Avatar(coordinator)])
