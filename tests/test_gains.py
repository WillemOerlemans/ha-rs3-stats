import json
from datetime import date

from custom_components.rs3.gains import (
    diff,
    gains_from,
    monday_of,
    tracker_from_dict,
    tracker_to_dict,
    update_tracker,
)

MONDAY = date(2026, 12, 14)
TUESDAY = date(2026, 12, 15)
WEDNESDAY = date(2026, 12, 16)
NEXT_MONDAY = date(2026, 12, 21)


def test_monday_of_a_wednesday() -> None:
    assert monday_of(date(2026, 12, 16)) == MONDAY


def test_diff() -> None:
    assert diff({'attack': 150}, {'attack': 100}) == {'attack': 50}


def test_new_day_fills_yesterday() -> None:
    tracker = update_tracker(None, MONDAY, {'attack': 100})
    tracker = update_tracker(tracker, TUESDAY, {'attack': 180})
    assert tracker.yesterday == {'attack': 80}
    assert tracker.day_start == {'attack': 180}


def test_same_day_keeps_day_start() -> None:
    tracker = update_tracker(None, MONDAY, {'attack': 100})
    tracker = update_tracker(tracker, TUESDAY, {'attack': 180})
    tracker = update_tracker(tracker, TUESDAY, {'attack': 200})
    assert tracker.yesterday == {'attack': 80}
    assert tracker.day_start == {'attack': 180}
    assert gains_from(tracker, {'attack': 200}).today == {'attack': 20}


def test_yesterday_empty_if_skipped_day() -> None:
    tracker = update_tracker(None, MONDAY, {'attack': 100})
    tracker = update_tracker(tracker, WEDNESDAY, {'attack': 180})
    assert tracker.yesterday == {}
    assert tracker.day_start == {'attack': 180}


def test_new_week_resets_week_start() -> None:
    tracker = update_tracker(None, MONDAY, {'attack': 100})
    tracker = update_tracker(tracker, TUESDAY, {'attack': 180})
    tracker = update_tracker(tracker, WEDNESDAY, {'attack': 200})
    assert tracker.week_start == {'attack': 100}
    tracker = update_tracker(tracker, NEXT_MONDAY, {'attack': 250})
    assert tracker.week_start == {'attack': 250}


def test_new_month_resets_month_start() -> None:
    tracker = update_tracker(None, date(2026, 11, 30), {'attack': 100})
    tracker = update_tracker(tracker, date(2026, 12, 1), {'attack': 150})
    assert tracker.month == date(2026, 12, 1)
    assert tracker.month_start == {'attack': 150}


def test_new_skill_not_in_start() -> None:
    tracker = update_tracker(None, MONDAY, {'attack': 100})
    tracker = update_tracker(tracker, TUESDAY, {'attack': 180, 'defence': 50})
    assert tracker.day_start == {'attack': 180, 'defence': 50}
    assert tracker.yesterday == {'attack': 80, 'defence': 0}


def test_saving_and_loading_tracker() -> None:
    tracker = update_tracker(None, MONDAY, {'attack': 100})
    tracker = update_tracker(tracker, TUESDAY, {'attack': 180})
    tracker = update_tracker(tracker, WEDNESDAY, {'attack': 200})
    saved = json.dumps(tracker_to_dict(tracker))
    loaded = tracker_from_dict(json.loads(saved))
    assert loaded == tracker
