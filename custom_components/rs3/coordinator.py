"""Fetch RS3 data once an hour and share it with all entities."""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import RS3Client, RS3Error
from .calc import (
    PlayerStats,
    QuestSummary,
    activity_id,
    find_level_ups,
    new_activities,
    parse_activities,
    parse_clues,
    parse_minigames,
    parse_player,
    parse_quests,
    parse_ranks,
    parse_runescore,
)
from .const import DOMAIN, STORAGE_VERSION, storage_key
from .gains import (
    Tracker,
    XpGains,
    gains_from,
    tracker_from_dict,
    tracker_to_dict,
    update_tracker,
)

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class RS3Data:
    """Everything the sensors need."""

    stats: PlayerStats
    gains: XpGains
    ranks: dict[str, int]
    runescore: int | None
    clues: dict[str, int]
    minigames: dict[str, int]
    quests: QuestSummary
    activities: list[dict[str, str]]
    new_activities: list[dict[str, str]]
    level_ups: list[tuple[str, int]]
    updated: datetime
    has_hiscore: bool


type RS3ConfigEntry = ConfigEntry[RS3Coordinator]


class RS3Coordinator(DataUpdateCoordinator[RS3Data]):
    """Coordinate updates for one player."""

    config_entry: RS3ConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: RS3ConfigEntry, client: RS3Client
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(hours=1),
        )
        self._client = client
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, storage_key(entry.entry_id)
        )
        self._tracker: Tracker | None = None
        self._last_hiscore: dict[str, Any] = {}
        self._last_events: dict[str, Any] = {}
        self._seen: set[str] | None = None
        self._last_levels: dict[str, int] = {}

    async def _async_setup(self) -> None:
        """Load the saved tracker and the last hiscores."""
        stored = await self._store.async_load()
        if stored is None:
            return
        if 'tracker' in stored:
            self._tracker = tracker_from_dict(stored['tracker'])
            self._last_hiscore = stored.get('hiscore', {})
        else:
            self._tracker = tracker_from_dict(stored)

    async def _async_save(self) -> None:
        """Save the tracker and the last hiscores."""
        if self._tracker is None:
            return
        await self._store.async_save(
            {'tracker': tracker_to_dict(self._tracker), 'hiscore': self._last_hiscore}
        )

    async def _async_update_data(self) -> RS3Data:
        """Fetch fresh data; called by HA on the interval."""
        try:
            raw = await self._client.async_get_player_data()
        except RS3Error as err:
            msg = f'Error fetching data: {err}'
            raise UpdateFailed(msg) from err
        if not raw.get('skills'):
            msg = 'No skills in the player data, keeping the last known values.'
            raise UpdateFailed(msg)
        stats = parse_player(raw)
        try:
            hiscore = await self._client.async_get_hiscores()
            hiscore_changed = hiscore != self._last_hiscore
            self._last_hiscore = hiscore
        except RS3Error as err:
            _LOGGER.debug('Could not fetch hiscores, using last known: %s', err)
            hiscore = self._last_hiscore
            hiscore_changed = False

        try:
            events = await self._client.async_get_player_events()
            self._last_events = events
        except RS3Error as err:
            _LOGGER.debug('Could not fetch events, using last known: %s', err)
            events = self._last_events

        activities = parse_activities(events)
        new: list[dict[str, str]] = []
        if self._seen is not None:
            new = new_activities(activities, self._seen)
        self._seen = {activity_id(a) for a in activities}

        levels = {key: skill.virtual_level for key, skill in stats.skills.items()}
        level_ups = find_level_ups(self._last_levels, levels)
        self._last_levels = levels

        xp = {key: skill.xp for key, skill in stats.skills.items()}
        today = dt_util.now().date()
        tracker = update_tracker(self._tracker, today, xp)
        tracker_changed = tracker != self._tracker
        self._tracker = tracker
        if tracker_changed or hiscore_changed:
            await self._async_save()
        return RS3Data(
            stats=stats,
            gains=gains_from(tracker, xp),
            ranks=parse_ranks(hiscore),
            runescore=parse_runescore(hiscore),
            clues=parse_clues(hiscore),
            minigames=parse_minigames(hiscore),
            quests=parse_quests(raw),
            activities=activities,
            new_activities=new,
            level_ups=level_ups,
            updated=dt_util.utcnow(),
            has_hiscore=bool(hiscore),
        )
