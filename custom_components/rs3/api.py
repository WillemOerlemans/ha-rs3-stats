"""Small client for the RuneScape Platform API."""

from typing import Any
from urllib.parse import quote

import aiohttp

USER_AGENT = 'ha-rs3-stats/0.1.0 (+https://github.com/WillemOerlemans/ha-rs3-stats)'
BASE_URL = 'https://secure.runescape.com/m=adventurers-log/api/v1'
HISCORES_URL = 'https://secure.runescape.com/m=hiscore/index_lite.json'
TIMEOUT = aiohttp.ClientTimeout(total=20)
HEADERS = {
    'User-Agent': USER_AGENT,
    'Accept': 'application/json',
}


class RS3Error(Exception):
    """Something went wrong talking to the API."""


class PlayerNotFound(RS3Error):
    """The API does not know this player."""


class RS3Client:
    """Fetch data for one player."""

    def __init__(self, session: aiohttp.ClientSession, player: str) -> None:
        """Initialize the client."""
        self._session = session
        self._player = player

    async def async_get_player_data(self) -> dict[str, Any]:
        """Return playerData with skills and quests."""
        name = quote(self._player)
        url = f'{BASE_URL}/playerData/{name}?includeSkills=true&includeQuests=true'

        try:
            async with self._session.get(
                url, headers=HEADERS, timeout=TIMEOUT
            ) as response:
                if response.status == 404:
                    msg = f'Player {self._player} not found'
                    raise PlayerNotFound(msg)
                response.raise_for_status()
                data: dict[str, Any] = await response.json()
        except (aiohttp.ClientError, TimeoutError) as err:
            msg = f'Could not fetch data for {self._player}: {err}'
            raise RS3Error(msg) from err

        return data

    async def async_get_hiscores(self) -> dict[str, Any]:
        """Fetch the hiscores of the player."""
        name = quote(self._player)
        url = f'{HISCORES_URL}?player={name}'

        try:
            async with self._session.get(
                url, headers=HEADERS, timeout=TIMEOUT
            ) as response:
                response.raise_for_status()
                data: dict[str, Any] = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            msg = f'Could not fetch hiscores for {self._player}: {err}'
            raise RS3Error(msg) from err

        return data

    async def async_get_player_events(self) -> dict[str, Any]:
        """Return the last 20 Adventurer's Log events."""
        name = quote(self._player)
        url = f'{BASE_URL}/playerEvents/{name}'

        try:
            async with self._session.get(
                url, headers=HEADERS, timeout=TIMEOUT
            ) as response:
                response.raise_for_status()
                data: dict[str, Any] = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            msg = f'Could not fetch events for {self._player}: {err}'
            raise RS3Error(msg) from err

        return data
