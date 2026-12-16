# RS3 Stats for Home Assistant

Track your **RuneScape 3** progress in Home Assistant: XP and levels for every skill, daily/weekly/monthly XP gains, ranks, RuneScore, clue scrolls, minigames, open quests, your Adventurer's Log, level-up events and your avatar.

Everything is built as small building blocks, so you can make your own RS3 dashboard and automations ("build your own RS3 tracker").

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=WillemOerlemans&repository=ha-rs3-stats&category=integration)

> **Unofficial.** This is a fan-made project. It is not affiliated with, endorsed by or supported by Jagex.
> RuneScape is a registered trademark of Jagex Ltd. All game data comes from Jagex's public RuneMetrics and hiscores pages.

---

## Features

- **One sensor per skill** (29): XP as the state, with level, virtual level, rank, XP to next level, progress and XP gained today/yesterday/this week/this month as attributes.
- **Totals**: total XP, total level, virtual total level, combat level, quest points.
- **XP gains**: today, yesterday, this week, this month (survive restarts).
- **Hiscores**: overall rank, RuneScore, clue scrolls per tier, minigame scores.
- **Quests**: number of open quests, with the full list (difficulty, quest points, whether you can start it now, wiki link).
- **Adventurer's Log**: the latest 20 entries.
- **Events** for automations: a new Adventurer's Log entry, and every level-up.
- **Avatar** as an image entity.
- Long-term statistics on all XP sensors, so the built-in *Statistics graph* card can show XP per day, week or month.
- English and Dutch translations.

## Requirements

- Home Assistant **2026.3** or newer.
- Your **RuneMetrics profile must be public**, otherwise Jagex does not share your stats.
- For the Adventurer's Log and its events: turn on **RuneMetrics Event Log** in the game (*Settings → Gameplay → Chat & Social*).

## Installation

### Marketplace / HACS (recommended)

Since Home Assistant 2026.11, HACS is built in as the **Marketplace**.

1. Click the button above, or go to **Settings → Marketplace → Add via link** and paste `https://github.com/WillemOerlemans/ha-rs3-stats`. Adding a custom repository asks you to connect a GitHub account once.
2. Open **RS3 Stats** and click **Install**.
3. Restart Home Assistant.

### Manual

Copy `custom_components/rs3` into the `custom_components` folder of your Home Assistant configuration and restart.

## Configuration

[![Open your Home Assistant instance and start setting up RS3 Stats.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=rs3)

**Settings → Devices & services → Add integration → RS3 Stats**, then enter a player name. You can add more than one player; each player becomes its own device.

## Entities

Entity IDs start with the player name, for example `sensor.your_player_total_xp` (in the examples below, replace `your_player` with your own player name). The IDs are always English, whatever the language of your Home Assistant; the names are translated. (Players added before v0.2.0 are moved to the new IDs automatically from v0.2.1, keeping their history.)

### Skills (29 sensors)

State: **XP** of the skill. Attributes:

| Attribute | Meaning |
|---|---|
| `level` | Official level (max 99 or 120) |
| `virtual_level` | Level calculated from XP, up to 120 (Invention 150) |
| `rank` | Hiscores rank for this skill |
| `xp_to_next` | XP needed for the next level (above the max level: to 200M) |
| `progress` | Progress towards that goal, in percent |
| `today`, `yesterday`, `week`, `month` | XP gained in that period |

### Player sensors

| Sensor | State | Attributes |
|---|---|---|
| Total XP | total XP | |
| Total level | official total level | |
| Virtual total level | sum of virtual levels | |
| Combat level | combat level | |
| Quest points | quest points | `max` |
| XP today / yesterday / this week / this month | XP gained | |
| Rank | overall hiscores rank | |
| RuneScore | RuneScore | |
| Clue scrolls | total clues completed | `easy`, `medium`, `hard`, `elite`, `master` |
| Minigames | number of minigames with a score | one attribute per minigame |
| Open quests | number of quests not completed | `completed`, `started`, `not_started`, `can_start`, `open` (list) |
| Recent activity | newest Adventurer's Log entry | `activities` (latest 20) |
| Last update | time of the last successful update (diagnostic) | |

Attributes are not stored in the recorder database, so they do not grow your database.

### Events

| Entity | Event type | Event data |
|---|---|---|
| Adventurer's Log | `activity` | `date`, `text`, `details`, `type` |
| Level up | `level_up` | `skill`, `level` |

Events only fire for things that happen while Home Assistant is running. Right after a restart nothing fires, so you never get a flood of old notifications.

### Button

| Entity | |
|---|---|
| Refresh | fetch new data right away |

### Image

| Entity | |
|---|---|
| Avatar | the player's chat head |

## Examples

### Notification on a level-up

```yaml
triggers:
  - trigger: state
    entity_id: event.your_player_level_up
    not_from: unavailable
actions:
  - action: notify.notify
    data:
      title: "RuneScape level-up! 🎉"
      message: >
        {{ trigger.to_state.attributes.skill }}
        {{ trigger.to_state.attributes.level }}
```

### Notification on a new Adventurer's Log entry

```yaml
triggers:
  - trigger: state
    entity_id: event.your_player_adventurers_log
    not_from: unavailable
actions:
  - action: notify.notify
    data:
      title: "Adventurer's Log"
      message: "{{ trigger.to_state.attributes.text }}"
```

### XP per day for one skill

```yaml
type: statistics-graph
entities:
  - sensor.your_player_fishing
stat_types:
  - change
period: day
days_to_show: 30
chart_type: bar
```

### Level of a skill in a template

```jinja
{{ state_attr('sensor.your_player_attack', 'virtual_level') }}
```

## Dashboard cards

Ready-made cards are in [`examples/cards`](examples/cards). Each part comes in two flavours:

| File | Needs | What you get |
|---|---|---|
| [`skills-basic.yaml`](examples/cards/skills-basic.yaml) | nothing (built-in Markdown card) | a table with every skill: icon, level, XP, XP today and rank |
| [`skills-advanced.yaml`](examples/cards/skills-advanced.yaml) | [button-card](https://github.com/custom-cards/button-card) | a tile per skill with a progress bar, XP today and rank; 2 columns on a phone, 4 on a tablet, 6 on a computer |
| [`profile-basic.yaml`](examples/cards/profile-basic.yaml) | nothing (built-in cards) | heading with refresh button, avatar, combat level, quest points and six tiles |
| [`profile-advanced.yaml`](examples/cards/profile-advanced.yaml) | [button-card](https://github.com/custom-cards/button-card) | the same, plus lowest and highest skill and how many skills are below max level, at max level and at 200M |
| [`compare-basic.yaml`](examples/cards/compare-basic.yaml) | nothing (built-in Markdown card) | two or more players side by side: level and XP per skill, the leader in bold |
| [`compare-advanced.yaml`](examples/cards/compare-advanced.yaml) | [button-card](https://github.com/custom-cards/button-card) | two to four players head to head: skills ahead, an Overall tile and a tile per skill with a bar per player, coloured by the leader |

The skills cards, the advanced profile card and the compare cards find your players by themselves; in `profile-basic.yaml` replace `your_player` with your player name (lowercase, spaces become `_`). With more than one player, the advanced skills and profile cards show the first one; make one card per player and set `variables: player:` to the player name. The advanced cards follow the language of Home Assistant (English or Dutch). Most cards are pasted as one card (+ Add card → Manual). Only `skills-advanced.yaml` has two parts: part 1 (the `rs3_skill` template) goes once in the raw configuration editor of your dashboard, part 2 is the card. The comments at the top of each file explain where to paste what.

![Advanced skills card](examples/cards/images/skills-advanced.png)

![Basic skills card](examples/cards/images/skills-basic.png)

![Advanced profile card](examples/cards/images/profile-advanced.png)

![Basic profile card](examples/cards/images/profile-basic.png)

![Compare card (advanced)](examples/cards/images/compare-advanced.png)

![Compare card (basic)](examples/cards/images/compare-basic.png)

Skill icons are loaded from the [RuneScape Wiki](https://runescape.wiki); they are not part of this integration.

## How it works

Once an hour the integration asks Jagex for:

- RuneMetrics player data (skills, quests),
- the hiscores (ranks, RuneScore, clues, minigames),
- RuneMetrics player events (Adventurer's Log).

Jagex caches RuneMetrics data for about 10 minutes, so polling more often would not give newer data. If the hiscores or the Adventurer's Log are temporarily unavailable, the last known values are kept. To update right now, use the action `homeassistant.update_entity` on one of the sensors.

XP gains (today, week, month) are calculated by the integration itself and saved in Home Assistant's storage, so they survive a restart.

## Troubleshooting

- **"Player not found"** while adding: check the spelling, and make sure the RuneMetrics profile is public.
- **Recent activity stays empty**: turn on *RuneMetrics Event Log* in the game settings.
- **Debug logging**:
  ```yaml
  logger:
    logs:
      custom_components.rs3: debug
  ```

## Contributing

Issues and pull requests are welcome. Development uses [uv](https://docs.astral.sh/uv/), ruff, mypy (strict) and pytest:

```bash
uv sync
uv run ruff check
uv run mypy
uv run pytest
```

## License

See [LICENSE](LICENSE).
