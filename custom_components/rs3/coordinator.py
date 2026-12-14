"""Fetch RS3 data once an hour and share it with all entities."""

import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import RS3Client, RS3Error
from .calc import PlayerStats, parse_player
from .const import DOMAIN, STORAGE_VERSION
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
            hass, STORAGE_VERSION, f'{DOMAIN}.{entry.entry_id}'
        )
        self._tracker: Tracker | None = None

    async def _async_setup(self) -> None:
        """Load the saved tracker."""
        stored = await self._store.async_load()
        if stored is not None:
            self._tracker = tracker_from_dict(stored)

    async def _async_update_data(self) -> RS3Data:
        """Fetch fresh data; called by HA on the interval."""
        try:
            raw = await self._client.async_get_player_data()
        except RS3Error as err:
            msg = f'Error fetching data: {err}'
            raise UpdateFailed(msg) from err
        stats = parse_player(raw)

        xp = {key: skill.xp for key, skill in stats.skills.items()}
        today = dt_util.now().date()
        tracker = update_tracker(self._tracker, today, xp)
        if tracker != self._tracker:
            self._tracker = tracker
            await self._store.async_save(tracker_to_dict(tracker))
        return RS3Data(stats=stats, gains=gains_from(tracker, xp))
