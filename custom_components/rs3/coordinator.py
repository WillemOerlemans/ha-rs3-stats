"""Fetch RS3 data once an hour and share it with all entities."""

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import RS3Client, RS3Error
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

type RS3ConfigEntry = ConfigEntry[RS3Coordinator]


class RS3Coordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate updates for one player."""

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

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch fresh data; called by HA on the interval."""
        try:
            return await self._client.async_get_player_data()
        except RS3Error as err:
            msg = f'Error fetching data: {err}'
            raise UpdateFailed(msg) from err
