from collections import Counter
import datetime
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from hypothesis import given, settings, strategies

import gitlab_push_events

GITLAB_EVENTS_OFFSET_PAGINATION_CAP = 10_000


class OffsetCappedPushEvents:
    def __init__(self, push_dates, cap):
        self.push_dates = sorted(push_dates)
        self.cap = cap

    def list(self, after, before="9999-12-31", **listing_options):
        window = [date for date in self.push_dates if after < date < before]
        return [
            SimpleNamespace(created_at=f"{date}T12:00:00.000Z")
            for date in window[: self.cap]
        ]


def offset_capped_gitlab(daily_push_counts, cap):
    push_dates = [
        date for date, count in daily_push_counts.items() for _ in range(count)
    ]
    return SimpleNamespace(
        auth=lambda: None, events=OffsetCappedPushEvents(push_dates, cap)
    )


def utc_today():
    return datetime.datetime.now(datetime.timezone.utc).date()


class ContributionDateTests(unittest.TestCase):
    def test_recent_pushes_survive_a_year_beyond_the_offset_cap(self):
        today = utc_today()
        daily_push_counts = {
            (today - datetime.timedelta(days=offset)).isoformat(): 40
            for offset in range(365)
        }
        gitlab_client = offset_capped_gitlab(
            daily_push_counts, GITLAB_EVENTS_OFFSET_PAGINATION_CAP
        )

        contributions = gitlab_push_events.get_contribution_dates(gitlab_client)

        self.assertEqual(contributions, Counter(daily_push_counts))

    @settings(deadline=None)
    @given(
        cap=strategies.integers(min_value=2, max_value=40),
        pushes_by_days_ago=strategies.dictionaries(
            keys=strategies.integers(min_value=0, max_value=364),
            values=strategies.integers(min_value=1, max_value=60),
            max_size=60,
        ),
    )
    def test_counts_every_push_unless_one_day_reaches_the_cap(
        self, cap, pushes_by_days_ago
    ):
        today = utc_today()
        daily_push_counts = {
            (today - datetime.timedelta(days=days_ago)).isoformat(): count
            for days_ago, count in pushes_by_days_ago.items()
        }
        gitlab_client = offset_capped_gitlab(daily_push_counts, cap)

        with patch.object(
            gitlab_push_events, "GITLAB_EVENTS_OFFSET_PAGINATION_LIMIT", cap
        ):
            if max(daily_push_counts.values(), default=0) < cap:
                contributions = gitlab_push_events.get_contribution_dates(gitlab_client)
                self.assertEqual(contributions, Counter(daily_push_counts))
            else:
                with self.assertRaises(RuntimeError):
                    gitlab_push_events.get_contribution_dates(gitlab_client)


if __name__ == "__main__":
    unittest.main()
