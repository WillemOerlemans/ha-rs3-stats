"""Track XP gained today, yesterday, this week and this month."""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Any


@dataclass(frozen=True)
class Tracker:
    """What we need to remember between updates (and restarts)."""

    day: date
    day_start: dict[str, int]
    yesterday: dict[str, int]
    week: date
    week_start: dict[str, int]
    month: date
    month_start: dict[str, int]


@dataclass(frozen=True)
class XpGains:
    """XP gained per skill."""

    today: dict[str, int]
    yesterday: dict[str, int]
    week: dict[str, int]
    month: dict[str, int]


def monday_of(day: date) -> date:
    """Return the Monday of the week that `day` is in."""
    return day - timedelta(days=day.weekday())


def diff(current: dict[str, int], start: dict[str, int]) -> dict[str, int]:
    """Return how much XP each skill gained since `start`."""
    return {skill: max(0, xp - start.get(skill, xp)) for skill, xp in current.items()}


def update_tracker(tracker: Tracker | None, today: date, xp: dict[str, int]) -> Tracker:
    """Return the tracker for `today`, starting a new day or week when needed."""
    if tracker is None:
        return Tracker(
            day=today,
            day_start=xp,
            yesterday={},
            week=monday_of(today),
            week_start=xp,
            month=today.replace(day=1),
            month_start=xp,
        )

    if tracker.day != today:
        if tracker.day == today - timedelta(days=1):
            yesterday = diff(xp, tracker.day_start)
        else:
            yesterday = {}
        tracker = replace(tracker, day=today, day_start=xp, yesterday=yesterday)

    if tracker.week != monday_of(today):
        tracker = replace(tracker, week=monday_of(today), week_start=xp)

    if tracker.month != today.replace(day=1):
        tracker = replace(tracker, month=today.replace(day=1), month_start=xp)

    return tracker


def gains_from(tracker: Tracker, xp: dict[str, int]) -> XpGains:
    """Return the gains for the current XP."""
    return XpGains(
        today=diff(xp, tracker.day_start),
        yesterday=tracker.yesterday,
        week=diff(xp, tracker.week_start),
        month=diff(xp, tracker.month_start),
    )


def tracker_to_dict(tracker: Tracker) -> dict[str, Any]:
    """Turn the tracker into something that can be saved as JSON."""
    return {
        'day': tracker.day.isoformat(),
        'day_start': tracker.day_start,
        'yesterday': tracker.yesterday,
        'week': tracker.week.isoformat(),
        'week_start': tracker.week_start,
        'month': tracker.month.isoformat(),
        'month_start': tracker.month_start,
    }


def tracker_from_dict(data: dict[str, Any]) -> Tracker:
    """Turn saved JSON back into a tracker."""
    return Tracker(
        day=date.fromisoformat(data['day']),
        day_start=data['day_start'],
        yesterday=data['yesterday'],
        week=date.fromisoformat(data['week']),
        week_start=data['week_start'],
        month=date.fromisoformat(data['month']),
        month_start=data['month_start'],
    )
