import datetime

from .github_style import (
    CELL_BORDER_RADIUS,
    CELL_GAP_PIXELS,
    CELL_SIZE_PIXELS,
    GITHUB_DARK_MODE_GREEN_PALETTE,
    GITHUB_DARK_MODE_LABEL_TEXT_COLOR,
    GRID_COLUMN_COUNT,
    GRID_ROW_COUNT,
    build_label_font_style,
)

MONTH_ABBREVIATIONS = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]

DAY_OF_WEEK_LABELS_WITH_ROW_INDEX = [
    (1, "Mon"),
    (3, "Wed"),
    (5, "Fri"),
]

MINIMUM_MONTH_LABEL_SPACING_COLUMNS = 3


def contribution_count_to_color_level(contribution_count):
    if contribution_count == 0:
        return GITHUB_DARK_MODE_GREEN_PALETTE[0]
    if contribution_count < 3:
        return GITHUB_DARK_MODE_GREEN_PALETTE[1]
    if contribution_count < 6:
        return GITHUB_DARK_MODE_GREEN_PALETTE[2]
    if contribution_count < 10:
        return GITHUB_DARK_MODE_GREEN_PALETTE[3]
    return GITHUB_DARK_MODE_GREEN_PALETTE[4]


def calculate_sunday_aligned_start_date(reference_date):
    days_since_sunday = (reference_date.weekday() + 1) % 7
    return reference_date - datetime.timedelta(days=days_since_sunday)


def month_label_week_indexes(sunday_aligned_start_date):
    month_start_week_indexes = [
        week_index
        for week_index in range(GRID_COLUMN_COUNT)
        if (sunday_aligned_start_date + datetime.timedelta(weeks=week_index)).day <= 7
    ]
    if month_start_week_indexes[0] >= MINIMUM_MONTH_LABEL_SPACING_COLUMNS:
        return [0, *month_start_week_indexes]
    return month_start_week_indexes


def add_month_labels_to_drawing(
    drawing, sunday_aligned_start_date, grid_area_left_x, month_label_baseline_y
):
    for week_index in month_label_week_indexes(sunday_aligned_start_date):
        first_day_of_week = sunday_aligned_start_date + datetime.timedelta(
            weeks=week_index
        )
        label_x = grid_area_left_x + week_index * (CELL_SIZE_PIXELS + CELL_GAP_PIXELS)
        drawing.add(
            drawing.text(
                MONTH_ABBREVIATIONS[first_day_of_week.month - 1],
                insert=(label_x, month_label_baseline_y),
                fill=GITHUB_DARK_MODE_LABEL_TEXT_COLOR,
                style=build_label_font_style(12),
            )
        )


def add_day_of_week_labels_to_drawing(drawing, grid_area_left_x, grid_top_y):
    label_right_edge_x = grid_area_left_x - 6
    for row_index, label_text in DAY_OF_WEEK_LABELS_WITH_ROW_INDEX:
        label_y = grid_top_y + row_index * (CELL_SIZE_PIXELS + CELL_GAP_PIXELS) + 9
        drawing.add(
            drawing.text(
                label_text,
                insert=(label_right_edge_x, label_y),
                fill=GITHUB_DARK_MODE_LABEL_TEXT_COLOR,
                style=build_label_font_style(12),
                text_anchor="end",
            )
        )


def add_contribution_cells_to_drawing(
    drawing,
    contribution_counter,
    sunday_aligned_start_date,
    one_year_ago_date,
    today_date,
    grid_area_left_x,
    grid_top_y,
):
    for week_index in range(GRID_COLUMN_COUNT):
        for day_of_week_index in range(GRID_ROW_COUNT):
            current_date = sunday_aligned_start_date + datetime.timedelta(
                weeks=week_index, days=day_of_week_index
            )
            if current_date < one_year_ago_date or current_date > today_date:
                continue

            date_string = current_date.isoformat()
            contribution_count = contribution_counter.get(date_string, 0)
            cell_fill_color = contribution_count_to_color_level(contribution_count)

            cell_x = grid_area_left_x + week_index * (
                CELL_SIZE_PIXELS + CELL_GAP_PIXELS
            )
            cell_y = grid_top_y + day_of_week_index * (
                CELL_SIZE_PIXELS + CELL_GAP_PIXELS
            )

            drawing.add(
                drawing.rect(
                    insert=(cell_x, cell_y),
                    size=(CELL_SIZE_PIXELS, CELL_SIZE_PIXELS),
                    fill=cell_fill_color,
                    rx=CELL_BORDER_RADIUS,
                    ry=CELL_BORDER_RADIUS,
                )
            )
