from custom_components.rs3.calc import (
    ELITE_XP_TABLE,
    SKILLS,
    combat_level,
    level_from_xp,
    parse_player,
)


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
            'attack': {'level': 99, 'fine_xp': 130_344_310},  # 13_034_431 XP
            'fishing': {'level': 50, 'fine_xp': 1_016_710},  # 101_671 XP
        },
    }
    stats = parse_player(data)

    assert stats.name == 'Testje'
    assert stats.quest_points == 12
    assert stats.total_xp == 13_136_102  # 13_034_431 + 101_671
    assert stats.total_level == 149  # 99 + 50, de rest staat op 0
    # 99 + 50 + 27 skills zonder XP die virtueel level 1 krijgen
    assert stats.virtual_total_level == 176
    assert stats.skills['fishing'].virtual_level == 50
