"""Refresh button for RS3 Stats."""

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import entity_id_for
from .coordinator import RS3ConfigEntry, RS3Coordinator
from .sensor import _device_info


class RS3RefreshButton(CoordinatorEntity[RS3Coordinator], ButtonEntity):
    """Fetch new data right away."""

    _attr_has_entity_name = True
    _attr_translation_key = 'refresh'
    _attr_icon = 'mdi:refresh'

    def __init__(self, coordinator: RS3Coordinator) -> None:
        """Initialize the button."""
        super().__init__(coordinator)
        player_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f'{player_id}_refresh'
        self.entity_id = entity_id_for(
            'button', coordinator.config_entry.title, 'refresh'
        )
        self._attr_device_info = _device_info(coordinator)

    async def async_press(self) -> None:
        """Ask the coordinator for new data."""
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RS3ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the refresh button for one player."""
    coordinator: RS3Coordinator = entry.runtime_data
    async_add_entities([RS3RefreshButton(coordinator)])
