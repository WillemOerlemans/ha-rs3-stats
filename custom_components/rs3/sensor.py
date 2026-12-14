"""Sensors for RS3 Stats."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .calc import SKILLS
from .const import DOMAIN
from .coordinator import RS3ConfigEntry, RS3Coordinator, RS3Data


@dataclass(frozen=True, kw_only=True)
class RS3SensorEntityDescription(SensorEntityDescription):
    """Describes one RS3 sensor."""

    value_fn: Callable[[RS3Data], int | None]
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
        value_fn=lambda data: data.ranks.get('overall'),
    ),
    RS3SensorEntityDescription(
        key='runescore',
        translation_key='runescore',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:star-circle',
        value_fn=lambda data: data.runescore,
    ),
    RS3SensorEntityDescription(
        key='clue_scrolls',
        translation_key='clue_scrolls',
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon='mdi:treasure-chest',
        value_fn=lambda data: sum(data.clues.values()),
        attrs_fn=lambda data: data.clues,
    ),
    RS3SensorEntityDescription(
        key='minigames',
        translation_key='minigames',
        state_class=SensorStateClass.MEASUREMENT,
        icon='mdi:gamepad',
        value_fn=lambda data: len(data.minigames),
        attrs_fn=lambda data: data.minigames,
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
        self._attr_device_info = _device_info(coordinator)

    @property
    def native_value(self) -> int | None:
        """Return the current value."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra attributes, if this sensor has them."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data)


class RS3SkillSensor(CoordinatorEntity[RS3Coordinator], SensorEntity):
    """Level, XP or XP gained of one skill."""

    _attr_has_entity_name = True
    _unrecorded_attributes = frozenset({'rank', 'today', 'yesterday', 'week', 'month'})

    def __init__(
        self, coordinator: RS3Coordinator, skill_key: str, skill_name: str, kind: str
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._skill_key = skill_key
        self._kind = kind
        player_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f'{player_id}_{skill_key}_{kind}'
        self._attr_device_info = _device_info(coordinator)

        if kind == 'xp':
            self._attr_name = f'{skill_name} XP'
            self._attr_native_unit_of_measurement = 'XP'
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        else:
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_name = f'{skill_name} level'

    @property
    def native_value(self) -> int | None:
        """Return the current value."""
        skill = self.coordinator.data.stats.skills[self._skill_key]
        if self._kind == 'xp':
            return skill.xp
        return skill.virtual_level

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the rank (level sensor) or the XP gained (XP sensor)."""
        if self._kind == 'level':
            return {'rank': self.coordinator.data.ranks.get(self._skill_key)}
        gains = self.coordinator.data.gains
        return {
            'today': gains.today.get(self._skill_key, 0),
            'yesterday': gains.yesterday.get(self._skill_key, 0),
            'week': gains.week.get(self._skill_key, 0),
            'month': gains.month.get(self._skill_key, 0),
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
        entities.append(RS3SkillSensor(coordinator, skill_key, skill_name, 'level'))
        entities.append(RS3SkillSensor(coordinator, skill_key, skill_name, 'xp'))
    async_add_entities(entities)
