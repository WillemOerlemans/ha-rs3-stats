"""Sensors for RS3 Stats."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import MATCH_ALL, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .calc import SKILLS, level_progress
from .const import DOMAIN, entity_id_for
from .coordinator import RS3ConfigEntry, RS3Coordinator, RS3Data


@dataclass(frozen=True, kw_only=True)
class RS3SensorEntityDescription(SensorEntityDescription):
    """Describes one RS3 sensor."""

    value_fn: Callable[[RS3Data], int | str | datetime | None]
    attrs_fn: Callable[[RS3Data], dict[str, Any]] | None = None


SENSORS: tuple[RS3SensorEntityDescription, ...] = (
    RS3SensorEntityDescription(
        key='total_xp',
        translation_key='total_xp',
        native_unit_of_measurement='XP',
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon='mdi:sword-cross',
        value_fn=lambda data: data.stats.total_xp,
    ),
    RS3SensorEntityDescription(
        key='total_level',
        translation_key='total_level',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:trophy',
        value_fn=lambda data: data.stats.total_level,
    ),
    RS3SensorEntityDescription(
        key='virtual_total_level',
        translation_key='virtual_total_level',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:trophy',
        value_fn=lambda data: data.stats.virtual_total_level,
    ),
    RS3SensorEntityDescription(
        key='combat_level',
        translation_key='combat_level',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:shield',
        value_fn=lambda data: data.stats.combat_level,
    ),
    RS3SensorEntityDescription(
        key='quest_points',
        translation_key='quest_points',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:flag',
        value_fn=lambda data: data.stats.quest_points,
        attrs_fn=lambda data: {'max': data.quests.quest_points_max},
    ),
    RS3SensorEntityDescription(
        key='xp_today',
        translation_key='xp_today',
        native_unit_of_measurement='XP',
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon='mdi:calendar-today',
        value_fn=lambda data: sum(data.gains.today.values()),
    ),
    RS3SensorEntityDescription(
        key='xp_yesterday',
        translation_key='xp_yesterday',
        native_unit_of_measurement='XP',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:history',
        value_fn=lambda data: sum(data.gains.yesterday.values()),
    ),
    RS3SensorEntityDescription(
        key='xp_this_week',
        translation_key='xp_this_week',
        native_unit_of_measurement='XP',
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon='mdi:calendar-week',
        value_fn=lambda data: sum(data.gains.week.values()),
    ),
    RS3SensorEntityDescription(
        key='xp_this_month',
        translation_key='xp_this_month',
        native_unit_of_measurement='XP',
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon='mdi:calendar-month',
        value_fn=lambda data: sum(data.gains.month.values()),
    ),
    RS3SensorEntityDescription(
        key='rank',
        translation_key='rank',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:podium',
        value_fn=lambda data: data.ranks.get('overall') if data.has_hiscore else None,
    ),
    RS3SensorEntityDescription(
        key='runescore',
        translation_key='runescore',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:star-circle',
        value_fn=lambda data: data.runescore if data.has_hiscore else None,
    ),
    RS3SensorEntityDescription(
        key='clue_scrolls',
        translation_key='clue_scrolls',
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon='mdi:treasure-chest',
        value_fn=lambda data: sum(data.clues.values()) if data.has_hiscore else None,
        attrs_fn=lambda data: data.clues,
    ),
    RS3SensorEntityDescription(
        key='minigames',
        translation_key='minigames',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:gamepad',
        value_fn=lambda data: len(data.minigames) if data.has_hiscore else None,
        attrs_fn=lambda data: data.minigames,
    ),
    RS3SensorEntityDescription(
        key='quests',
        translation_key='quests',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:script-text',
        value_fn=lambda data: len(data.quests.open),
        attrs_fn=lambda data: {
            'completed': data.quests.completed,
            'started': data.quests.started,
            'not_started': data.quests.not_started,
            'can_start': data.quests.can_start,
            'open': data.quests.open,
        },
    ),
    RS3SensorEntityDescription(
        key='recent_activity',
        translation_key='recent_activity',
        icon='mdi:book-open-variant',
        value_fn=lambda data: data.activities[0]['text'] if data.activities else None,
        attrs_fn=lambda data: {'activities': data.activities},
    ),
    RS3SensorEntityDescription(
        key='last_update',
        translation_key='last_update',
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: data.updated,
    ),
)


def _device_info(coordinator: RS3Coordinator) -> DeviceInfo:
    """Return the device info for this player."""
    player_id = coordinator.config_entry.entry_id
    return DeviceInfo(
        identifiers={(DOMAIN, player_id)},
        name=coordinator.config_entry.title,
        entry_type=DeviceEntryType.SERVICE,
    )


class RS3Sensor(CoordinatorEntity[RS3Coordinator], SensorEntity):
    """One RS3 sensor."""

    _attr_has_entity_name = True
    entity_description: RS3SensorEntityDescription
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(
        self, coordinator: RS3Coordinator, description: RS3SensorEntityDescription
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        player_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f'{player_id}_{description.key}'
        self.entity_id = entity_id_for(
            'sensor', coordinator.config_entry.title, description.key
        )
        self._attr_device_info = _device_info(coordinator)

    @property
    def native_value(self) -> int | str | datetime | None:
        """Return the current value."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra attributes, if this sensor has them."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data)


class RS3SkillSensor(CoordinatorEntity[RS3Coordinator], SensorEntity):
    """XP of one skill, with level, rank, progress and gains as attributes."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = 'XP'
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(
        self, coordinator: RS3Coordinator, skill_key: str, skill_name: str
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._skill_key = skill_key
        player_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f'{player_id}_{skill_key}_xp'
        self.entity_id = entity_id_for(
            'sensor', coordinator.config_entry.title, skill_name
        )
        self._attr_device_info = _device_info(coordinator)
        self._attr_name = skill_name

    @property
    def native_value(self) -> int:
        """Return the XP of this skill."""
        return self.coordinator.data.stats.skills[self._skill_key].xp

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return level, rank, progress and XP gained."""
        data = self.coordinator.data
        skill = data.stats.skills[self._skill_key]
        xp_to_next, progress = level_progress(
            skill.xp, skill.virtual_level, elite=self._skill_key == 'invention'
        )
        return {
            'level': skill.level,
            'virtual_level': skill.virtual_level,
            'rank': data.ranks.get(self._skill_key),
            'xp_to_next': xp_to_next,
            'progress': progress,
            'today': data.gains.today.get(self._skill_key, 0),
            'yesterday': data.gains.yesterday.get(self._skill_key, 0),
            'week': data.gains.week.get(self._skill_key, 0),
            'month': data.gains.month.get(self._skill_key, 0),
        }


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RS3ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors for one player."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [
        RS3Sensor(coordinator, description) for description in SENSORS
    ]
    for skill_key, skill_name in SKILLS:
        entities.append(RS3SkillSensor(coordinator, skill_key, skill_name))
    async_add_entities(entities)
