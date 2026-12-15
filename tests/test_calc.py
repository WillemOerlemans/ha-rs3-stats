from custom_components.rs3.calc import (
    CLUE_TIERS,
    ELITE_XP_TABLE,
    SKILLS,
    activity_id,
    combat_level,
    level_from_xp,
    level_progress,
    new_activities,
    parse_activities,
    parse_clues,
    parse_minigames,
    parse_player,
    parse_quests,
    parse_ranks,
    parse_runescore,
    slugify,
)

HISCORE = {
    'skills': [
        {'name': 'Overall', 'rank': 1000},
        {'name': 'Attack', 'rank': 2000},
        {'name': 'Hitpoints', 'rank': 3000},
        {'name': 'Fishing', 'rank': -1},
    ],
    'activities': [
        {'name': 'Bounty Hunter', 'score': -1},
        {'name': 'RuneScore', 'score': 12345},
    ],
}

QUESTS = {
    'qp_max': 10,
    'quests': {
        '1': {
            'title': "Cook's Assistant",
            'difficulty': 0,
            'qp': 1,
            'eligible': True,
            'status': 'COMPLETED',
        },
        '2': {
            'title': 'Dragon Slayer',
            'difficulty': 2,
            'qp': 2,
            'eligible': True,
            'status': 'NOT_STARTED',
        },
        '3': {
            'title': 'Plague City',
            'difficulty': 0,
            'qp': 1,
            'eligible': True,
            'status': 'STARTED',
        },
        '4': {
            'title': 'While Guthix Sleeps',
            'difficulty': 4,
            'qp': 5,
            'eligible': False,
            'status': 'NOT_STARTED',
        },
        '5': {
            'title': 'Some quest series',
            'difficulty': 250,
            'qp': 0,
            'eligible': True,
            'status': 'NOT_STARTED',
        },
    },
}

ACTIVITIES = {
    'activities': [
        {'name': 'Cow tips', 'rank': -1, 'score': 0},
        {'name': 'GG: Resource Race', 'rank': 13996, 'score': 312},
        {'name': 'RuneScore', 'rank': 24400, 'score': 23040},
        {'name': 'Clue Scrolls (easy)', 'rank': 84813, 'score': 14},
        {'name': 'Clue Scrolls (master)', 'rank': 45212, 'score': 22},
    ],
}


def test_level_99_at_13_034_431_xp() -> None:
    assert level_from_xp(13_034_431) == 99


def test_level_1_at_zero_xp() -> None:
    assert level_from_xp(0) == 1


def test_xp_13_034_430_is_level_98() -> None:
    assert level_from_xp(13_034_430) == 98


def test_level_120_at_104273167_xp() -> None:
    assert level_from_xp(104_273_167) == 120


def test_level_120_at_200000000_xp() -> None:
    assert level_from_xp(200_000_000) == 120


def test_elite_skill_148_889_790_xp_is_level_140() -> None:
    assert level_from_xp(148_889_790, ELITE_XP_TABLE, 150) == 140


def test_combat_level_all_99_is_138() -> None:
    levels = {key: 99 for key, _ in SKILLS}
    assert combat_level(levels) == 138


def test_parse_player_totals() -> None:
    data = {
        'name': 'Testje',
        'qp': 12,
        'skills': {
            'attack': {'level': 99, 'fine_xp': 130_344_310},
            'fishing': {'level': 50, 'fine_xp': 1_016_710},
        },
    }
    stats = parse_player(data)

    assert stats.name == 'Testje'
    assert stats.quest_points == 12
    assert stats.total_xp == 13_136_102
    assert stats.total_level == 149
    assert stats.virtual_total_level == 176
    assert stats.skills['fishing'].virtual_level == 50


def test_parse_ranks_uses_hiscore_names() -> None:
    ranks = parse_ranks(HISCORE)
    assert ranks['overall'] == 1000
    assert ranks['hitpoints'] == 3000
    assert 'fishing' not in ranks


def test_parse_runescore() -> None:
    score = parse_runescore(HISCORE)
    assert score == 12345


def test_parse_runescore_missing() -> None:
    score = parse_runescore({'activities': []})
    assert score is None


def test_parse_ranks_missing_overall() -> None:
    ranks = parse_ranks({'skills': [{'name': 'Attack', 'rank': 2000}]})
    assert 'overall' not in ranks


def test_parse_empty_hiscore() -> None:
    assert parse_ranks({}) == {}
    assert parse_runescore({}) is None


def test_slugify() -> None:
    assert slugify('GG: Resource Race') == 'gg_resource_race'
    assert slugify('B.A Attackers') == 'b_a_attackers'
    assert slugify('Cow tips') == 'cow_tips'
    assert slugify('RuneScore') == 'runescore'
    assert slugify('Clue Scrolls (easy)') == 'clue_scrolls_easy'


def test_clues_are_parsed_correctly() -> None:
    clues = parse_clues(ACTIVITIES)
    assert clues['easy'] == 14
    assert clues['master'] == 22
    assert clues['medium'] == 0


def test_runescore_and_clues_are_not_minigames() -> None:
    minigames = parse_minigames(ACTIVITIES)
    assert 'runescore' not in minigames
    assert 'clue_scrolls_easy' not in minigames
    assert minigames['gg_resource_race'] == 312


def test_minigames_score_0_are_not_shown() -> None:
    minigames = parse_minigames(ACTIVITIES)
    assert 'cow_tips' not in minigames


def test_empty_hiscores() -> None:
    assert parse_ranks({}) == {}
    assert parse_runescore({}) is None
    assert parse_clues({}) == {tier: 0 for tier in CLUE_TIERS}
    assert parse_minigames({}) == {}


def test_progress_towards_next_level() -> None:
    xp_to_next, progress = level_progress(21_914_651, 104, elite=False)
    assert xp_to_next == 1_696_355
    assert progress == 23.8


def test_progress_at_max_xp() -> None:
    assert level_progress(200_000_000, 120, elite=False) == (0, 100.0)


def test_invention_uses_elite_table() -> None:
    xp_to_next, progress = level_progress(151_000_000, 140, elite=True)
    assert xp_to_next == 2_104_021
    assert progress == 50.1


def test_xp_is_equal_to_next_level() -> None:
    xp_to_next, progress = level_progress(83, 2, elite=False)
    assert xp_to_next == 91
    assert progress == 0.0


def test_quest_group_does_not_count() -> None:
    quests = parse_quests(QUESTS)
    assert quests.completed == 1
    assert quests.started == 1
    assert quests.not_started == 2
    assert quests.can_start == 2


def test_quest_order() -> None:
    quests = parse_quests(QUESTS)
    quest_titles = [q['title'] for q in quests.open]
    assert quest_titles == [
        'Plague City',
        'Dragon Slayer',
        'While Guthix Sleeps',
    ]


def test_wiki_links_correctly() -> None:
    quests = parse_quests(QUESTS)
    quest_links = [q['wiki'] for q in quests.open]
    assert quest_links == [
        'https://runescape.wiki/w/Plague_City',
        'https://runescape.wiki/w/Dragon_Slayer',
        'https://runescape.wiki/w/While_Guthix_Sleeps',
    ]


def test_open_quests_count() -> None:
    quests = parse_quests(QUESTS)
    assert len(quests.open) == 3


def test_parse_quests_empty() -> None:
    quests = parse_quests({})
    assert quests.completed == 0
    assert quests.can_start == 0
    assert quests.open == []
    assert quests.quest_points_max == 0


def test_activity_id() -> None:
    activity = {'date': '2023-01-01', 'text': 'Test Activity'}
    assert activity_id(activity) == '2023-01-01 Test Activity'


def test_new_activities() -> None:
    activities = [
        {'date': '2023-01-03', 'text': 'Test Activity 3'},
        {'date': '2023-01-02', 'text': 'Test Activity 2'},
        {'date': '2023-01-01', 'text': 'Test Activity 1'},
    ]
    seen = {'2023-01-01 Test Activity 1'}
    new = new_activities(activities, seen)
    assert len(new) == 2
    assert new[0]['text'] == 'Test Activity 2'
    assert new[1]['text'] == 'Test Activity 3'


def test_no_activities() -> None:
    assert new_activities([], set()) == []
    assert parse_activities({}) == []
