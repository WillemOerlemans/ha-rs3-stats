"""Event entities for RS3 Stats."""

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .calc import SKILLS
from .const import entity_id_for
from .coordinator import RS3ConfigEntry, RS3Coordinator, RS3Data
from .sensor import _device_info

SKILL_NAMES = dict(SKILLS)


class RS3ActivityEvent(CoordinatorEntity[RS3Coordinator], EventEntity):
    """Fires for every new line in the Adventurer's Log."""

    _attr_has_entity_name = True
    _attr_translation_key = 'adventurers_log'
    _attr_event_types = ['activity']
    _attr_icon = 'mdi:book-open-variant'

    def __init__(self, coordinator: RS3Coordinator) -> None:
        """Initialize the event entity."""
        super().__init__(coordinator)
        player_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f'{player_id}_adventurers_log'
        self.entity_id = entity_id_for(
            'event', coordinator.config_entry.title, 'adventurers_log'
        )
        self._attr_device_info = _device_info(coordinator)
        self._handled: RS3Data | None = None

    @callback
    def _handle_coordinator_update(self) -> None:
        """Fire one event per new activity."""
        data = self.coordinator.data
        if data is not self._handled:
            self._handled = data
            for activity in data.new_activities:
                self._trigger_event('activity', activity)
                self.async_write_ha_state()
        super()._handle_coordinator_update()


class RS3LevelUpEvent(CoordinatorEntity[RS3Coordinator], EventEntity):
    """Fires for every level up."""

    _attr_has_entity_name = True
    _attr_translation_key = 'level_up'
    _attr_event_types = ['level_up']
    _attr_icon = 'mdi:star'

    def __init__(self, coordinator: RS3Coordinator) -> None:
        """Initialize the event entity."""
        super().__init__(coordinator)
        player_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f'{player_id}_level_up'
        self.entity_id = entity_id_for(
            'event', coordinator.config_entry.title, 'level_up'
        )
        self._attr_device_info = _device_info(coordinator)
        self._handled: RS3Data | None = None

    @callback
    def _handle_coordinator_update(self) -> None:
        """Fire one event per level up."""
        data = self.coordinator.data
        if data is not self._handled:
            self._handled = data
            for skill, level in data.level_ups:
                self._trigger_event(
                    'level_up', {'skill': SKILL_NAMES[skill], 'level': level}
                )
                self.async_write_ha_state()
        super()._handle_coordinator_update()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RS3ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the event entities for one player."""
    coordinator: RS3Coordinator = entry.runtime_data
    async_add_entities(
        [
            RS3ActivityEvent(coordinator),
            RS3LevelUpEvent(coordinator),
        ]
    )
