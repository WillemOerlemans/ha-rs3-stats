"""Pure calculations on RuneScape player data (no Home Assistant code here)."""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

MAX_XP = 200_000_000

# (key in the API, name in the game), in game order
SKILLS: tuple[tuple[str, str], ...] = (
    ('attack', 'Attack'),
    ('defence', 'Defence'),
    ('strength', 'Strength'),
    ('hitpoints', 'Constitution'),
    ('ranged', 'Ranged'),
    ('prayer', 'Prayer'),
    ('magic', 'Magic'),
    ('cooking', 'Cooking'),
    ('woodcutting', 'Woodcutting'),
    ('fletching', 'Fletching'),
    ('fishing', 'Fishing'),
    ('firemaking', 'Firemaking'),
    ('crafting', 'Crafting'),
    ('smithing', 'Smithing'),
    ('mining', 'Mining'),
    ('herblore', 'Herblore'),
    ('agility', 'Agility'),
    ('thieving', 'Thieving'),
    ('slayer', 'Slayer'),
    ('farming', 'Farming'),
    ('runecraft', 'Runecrafting'),
    ('hunter', 'Hunter'),
    ('construction', 'Construction'),
    ('summoning', 'Summoning'),
    ('dungeoneering', 'Dungeoneering'),
    ('divination', 'Divination'),
    ('invention', 'Invention'),
    ('archaeology', 'Archaeology'),
    ('necromancy', 'Necromancy'),
)

# XP needed for each level of an elite skill (Invention); index = level.
# Index 0 is unused so that ELITE_XP_TABLE[1] is level 1, like XP_TABLE.
# Source: RuneScape Wiki, https://runescape.wiki/w/Experience (CC BY-NC-SA 3.0)
ELITE_XP_TABLE: tuple[int, ...] = (
    0,
    0,
    830,
    1_861,
    2_902,
    3_980,
    5_126,
    6_380,
    7_787,
    9_400,
    11_275,
    13_605,
    16_372,
    19_656,
    23_546,
    28_134,
    33_520,
    39_809,
    47_109,
    55_535,
    65_209,
    77_190,
    90_811,
    106_221,
    123_573,
    143_025,
    164_742,
    188_893,
    215_651,
    245_196,
    277_713,
    316_311,
    358_547,
    404_634,
    454_796,
    509_259,
    568_254,
    632_019,
    700_797,
    774_834,
    854_383,
    946_227,
    1_044_569,
    1_149_696,
    1_261_903,
    1_381_488,
    1_508_756,
    1_644_015,
    1_787_581,
    1_939_773,
    2_100_917,
    2_283_490,
    2_476_369,
    2_679_917,
    2_894_505,
    3_120_508,
    3_358_307,
    3_608_290,
    3_870_846,
    4_146_374,
    4_435_275,
    4_758_122,
    5_096_111,
    5_449_685,
    5_819_299,
    6_205_407,
    6_608_473,
    7_028_964,
    7_467_354,
    7_924_122,
    8_399_751,
    8_925_664,
    9_472_665,
    10_041_285,
    10_632_061,
    11_245_538,
    11_882_262,
    12_542_789,
    13_227_679,
    13_937_496,
    14_672_812,
    15_478_994,
    16_313_404,
    17_176_661,
    18_069_395,
    18_992_239,
    19_945_833,
    20_930_821,
    21_947_856,
    22_997_593,
    24_080_695,
    25_259_906,
    26_475_754,
    27_728_955,
    29_020_233,
    30_350_318,
    31_719_944,
    33_129_852,
    34_580_790,
    36_073_511,
    37_608_773,
    39_270_442,
    40_978_509,
    42_733_789,
    44_537_107,
    46_389_292,
    48_291_180,
    50_243_611,
    52_247_435,
    54_303_504,
    56_412_678,
    58_575_824,
    60_793_812,
    63_067_521,
    65_397_835,
    67_785_643,
    70_231_841,
    72_737_330,
    75_303_019,
    77_929_820,
    80_618_654,
    83_370_445,
    86_186_124,
    89_066_630,
    92_012_904,
    95_025_896,
    98_106_559,
    101_255_855,
    104_474_750,
    107_764_216,
    111_125_230,
    114_558_777,
    118_065_845,
    121_647_430,
    125_304_532,
    129_038_159,
    132_849_323,
    136_739_041,
    140_708_338,
    144_758_242,
    148_889_790,
    153_104_021,
    157_401_983,
    161_784_728,
    166_253_312,
    170_808_801,
    175_452_262,
    180_184_770,
    185_007_406,
    189_921_255,
    194_927_409,
)

CLUE_TIERS = ('easy', 'medium', 'hard', 'elite', 'master')

DIFFICULTIES = {
    0: 'Novice',
    1: 'Intermediate',
    2: 'Experienced',
    3: 'Master',
    4: 'Grandmaster',
}
QUEST_GROUP = 250


@dataclass(frozen=True)
class SkillStats:
    """Stats for one skill."""

    name: str
    level: int
    virtual_level: int
    xp: int


@dataclass(frozen=True)
class PlayerStats:
    """Everything the sensors need for one player."""

    name: str
    total_xp: int
    total_level: int
    virtual_total_level: int
    combat_level: int
    quest_points: int
    skills: dict[str, SkillStats]


@dataclass(frozen=True)
class QuestSummary:
    """Quest totals and the list of quests that are not completed yet."""

    quest_points_max: int
    completed: int
    started: int
    not_started: int
    can_start: int
    open: list[dict[str, Any]]


def xp_table(max_level: int = 126) -> list[int]:
    """Return the XP needed for each level; index = level."""
    table = [0] * (max_level + 1)
    xp_points = 0
    for level in range(1, max_level):
        xp_points += int(level + 300 * 2 ** (level / 7))
        table[level + 1] = xp_points // 4
    return table


XP_TABLE = xp_table()


def level_from_xp(
    xp: int, table: Sequence[int] = XP_TABLE, max_level: int = 120
) -> int:
    """Return the (virtual) level that belongs to this much XP."""
    level = 1
    while level < max_level and xp >= table[level + 1]:
        level += 1
    return level


def combat_level(levels: dict[str, int]) -> int:
    """Return the RS3 combat level (formula from the wiki)."""
    combat = max(
        levels['attack'] + levels['strength'],
        2 * levels['magic'],
        2 * levels['ranged'],
        2 * levels['necromancy'],
    )
    return int(
        (
            1.3 * combat
            + levels['defence']
            + levels['hitpoints']
            + levels['prayer'] // 2
            + levels['summoning'] // 2
        )
        / 4
    )


def parse_player(data: dict[str, Any]) -> PlayerStats:
    """Turn the raw playerData JSON into PlayerStats."""
    skills: dict[str, SkillStats] = {}
    for key, name in SKILLS:
        raw = data.get('skills', {}).get(key, {})
        xp = int(raw.get('fine_xp', 0)) // 10  # API returns 10x the actual XP
        level = int(raw.get('level', 0))
        if key == 'invention':
            virtual_level = level_from_xp(xp, ELITE_XP_TABLE, 150)
        else:
            virtual_level = level_from_xp(xp)
        skills[key] = SkillStats(
            name=name, level=level, virtual_level=virtual_level, xp=xp
        )
    total_xp = sum(s.xp for s in skills.values())
    total_level = sum(s.level for s in skills.values())
    virtual_total_level = sum(s.virtual_level for s in skills.values())
    levels = {key: s.level for key, s in skills.items()}

    return PlayerStats(
        name=data.get('name', ''),
        total_xp=total_xp,
        total_level=total_level,
        virtual_total_level=virtual_total_level,
        combat_level=combat_level(levels),
        quest_points=int(data.get('qp', 0)),
        skills=skills,
    )


def parse_ranks(hiscore: dict[str, Any]) -> dict[str, int]:
    """Return the rank per skill key, plus 'overall'.

    Skills without a rank (-1) are left out.
    """
    by_name = {
        entry['name'].lower(): int(entry['rank']) for entry in hiscore.get('skills', [])
    }
    ranks: dict[str, int] = {}
    for key, name in SKILLS:
        rank = by_name.get(name.lower(), by_name.get(key, -1))
        if rank > 0:
            ranks[key] = rank
    overall = by_name.get('overall', -1)
    if overall > 0:
        ranks['overall'] = overall
    return ranks


def parse_runescore(hiscore: dict[str, Any]) -> int | None:
    """Return the RuneScore, or None if it is not there."""
    for entry in hiscore.get('activities', []):
        if entry.get('name', '').lower() == 'runescore':
            return int(entry.get('score', 0))
    return None


def slugify(name: str) -> str:
    """Turn 'GG: Resource Race' into 'gg_resource_race'."""
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')


def _activity_scores(hiscore: dict[str, Any]) -> dict[str, int]:
    """Return the score per activity name (lower case)."""
    return {
        entry['name'].lower(): int(entry['score'])
        for entry in hiscore.get('activities', [])
    }


def parse_clues(hiscore: dict[str, Any]) -> dict[str, int]:
    """Return the number of clue scrolls per tier."""
    scores = _activity_scores(hiscore)
    return {
        tier: max(0, scores.get(f'clue scrolls ({tier})', 0)) for tier in CLUE_TIERS
    }


def parse_minigames(hiscore: dict[str, Any]) -> dict[str, int]:
    """Return the score per minigame, leaving out clues and RuneScore."""
    scores = _activity_scores(hiscore)
    return {
        slugify(name): score
        for name, score in scores.items()
        if score > 0 and not name.startswith('clue scrolls') and name != 'runescore'
    }


def level_progress(xp: int, virtual_level: int, elite: bool) -> tuple[int, float]:
    """Return XP to next level and percentage progress to next level."""
    table: Sequence[int]
    if elite:
        table = ELITE_XP_TABLE
        max_level = 150
    else:
        table = XP_TABLE
        max_level = 120

    if xp >= MAX_XP:
        return 0, 100.0

    if virtual_level >= max_level:
        start_xp = table[max_level]
        goal_xp = MAX_XP
    else:
        start_xp = table[virtual_level]
        goal_xp = table[virtual_level + 1]

    xp_to_next = goal_xp - xp
    progress = round((xp - start_xp) / (goal_xp - start_xp) * 100, 1)
    return xp_to_next, progress


def parse_quests(data: dict[str, Any]) -> QuestSummary:
    """Count quests by status and list the open ones."""
    completed = 0
    started = 0
    not_started = 0
    can_start = 0
    open_quests: list[dict[str, Any]] = []

    for q in data.get('quests', {}).values():
        if q.get('difficulty') == QUEST_GROUP:
            continue
        status = q.get('status')
        if status == 'COMPLETED':
            completed += 1
            continue
        if status == 'STARTED':
            started += 1
        else:
            not_started += 1
        if q.get('eligible'):
            can_start += 1
        title = q.get('title', '?')
        difficulty = q.get('difficulty', 0)
        open_quests.append(
            {
                'title': title,
                'status': 'started' if status == 'STARTED' else 'not_started',
                'qp': q.get('qp', 0),
                'can_start': bool(q.get('eligible')),
                'difficulty': DIFFICULTIES.get(difficulty, 'Unknown'),
                'wiki': 'https://runescape.wiki/w/'
                + quote(title.replace(' ', '_'), safe="/'"),
                '_order': difficulty,
            }
        )

    open_quests.sort(key=lambda q: (not q['can_start'], q['_order'], q['title']))
    for q in open_quests:
        del q['_order']

    return QuestSummary(
        quest_points_max=int(data.get('qp_max', 0)),
        completed=completed,
        started=started,
        not_started=not_started,
        can_start=can_start,
        open=open_quests,
    )


def parse_activities(data: dict[str, Any]) -> list[dict[str, str]]:
    """Return the Adventurer's Log events, newest first."""
    events: list[dict[str, str]] = []
    for event in data.get('events', []):
        events.append(
            {
                'date': event.get('date', ''),
                'text': event.get('text', ''),
                'details': event.get('details', ''),
                'type': event.get('type', ''),
            }
        )
    return events


def activity_id(activity: dict[str, str]) -> str:
    """Return a unique id for one activity: date + text."""
    return f'{activity.get("date", "")} {activity.get("text", "")}'


def new_activities(
    activities: list[dict[str, str]], seen: set[str]
) -> list[dict[str, str]]:
    """Return the activities whose id is not in seen, oldest first."""
    new: list[dict[str, str]] = []
    for activity in reversed(activities):
        if activity_id(activity) not in seen:
            new.append(activity)
    return new


def find_level_ups(old: dict[str, int], new: dict[str, int]) -> list[tuple[str, int]]:
    """Return (skill key, new level) for every skill whose level went up."""
    level_ups: list[tuple[str, int]] = []
    for skill, new_level in new.items():
        if skill not in old:
            continue
        if new_level > old[skill]:
            level_ups.append((skill, new_level))
    return level_ups
