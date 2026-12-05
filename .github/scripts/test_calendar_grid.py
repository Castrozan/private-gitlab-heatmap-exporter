import datetime
import unittest

from hypothesis import given, strategies

from contribution_heatmap.calendar_grid import (
    MINIMUM_MONTH_LABEL_SPACING_COLUMNS,
    calculate_sunday_aligned_start_date,
    month_label_week_indexes,
)
from contribution_heatmap.github_style import GRID_COLUMN_COUNT


class MonthLabelTests(unittest.TestCase):
    @given(
        reference_date=strategies.dates(
            min_value=datetime.date(2000, 1, 1), max_value=datetime.date(2100, 1, 1)
        )
    )
    def test_labels_every_month_start_and_room_permitting_the_leading_month(
        self, reference_date
    ):
        sunday_aligned_start_date = calculate_sunday_aligned_start_date(reference_date)
        month_start_week_indexes = [
            week_index
            for week_index in range(GRID_COLUMN_COUNT)
            if (sunday_aligned_start_date + datetime.timedelta(weeks=week_index)).day
            <= 7
        ]

        labeled_week_indexes = month_label_week_indexes(sunday_aligned_start_date)

        self.assertEqual(
            [index for index in labeled_week_indexes if index != 0],
            [index for index in month_start_week_indexes if index != 0],
        )
        self.assertEqual(
            0 in labeled_week_indexes,
            month_start_week_indexes[0] == 0
            or month_start_week_indexes[0] >= MINIMUM_MONTH_LABEL_SPACING_COLUMNS,
        )
        for left, right in zip(labeled_week_indexes, labeled_week_indexes[1:]):
            self.assertGreaterEqual(right - left, MINIMUM_MONTH_LABEL_SPACING_COLUMNS)

    def test_a_month_starting_twice_in_one_calendar_is_labeled_both_times(self):
        labeled_week_indexes = month_label_week_indexes(datetime.date(2025, 12, 7))

        self.assertEqual(labeled_week_indexes[0], 0)
        self.assertEqual(labeled_week_indexes[-1], 52)


if __name__ == "__main__":
    unittest.main()
