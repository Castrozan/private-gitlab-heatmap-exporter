import datetime

import svgwrite

from .calendar_grid import (
    add_contribution_cells_to_drawing,
    add_day_of_week_labels_to_drawing,
    add_month_labels_to_drawing,
    calculate_sunday_aligned_start_date,
)
from .github_style import (
    CARD_PADDING,
    CELL_BORDER_RADIUS,
    CELL_GAP_PIXELS,
    CELL_SIZE_PIXELS,
    DAY_OF_WEEK_LABEL_WIDTH,
    GITHUB_DARK_MODE_CARD_BACKGROUND_COLOR,
    GITHUB_DARK_MODE_CARD_BORDER_COLOR,
    GITHUB_DARK_MODE_GREEN_PALETTE,
    GITHUB_DARK_MODE_HEADER_TEXT_COLOR,
    GITHUB_DARK_MODE_LABEL_TEXT_COLOR,
    GRID_COLUMN_COUNT,
    GRID_ROW_COUNT,
    HEADER_TEXT_HEIGHT,
    LEGEND_ROW_HEIGHT,
    LEGEND_TOP_MARGIN,
    MONTH_LABEL_ROW_HEIGHT,
    build_label_font_style,
)


def calculate_total_svg_dimensions():
    grid_width = (
        GRID_COLUMN_COUNT * (CELL_SIZE_PIXELS + CELL_GAP_PIXELS) - CELL_GAP_PIXELS
    )
    grid_height = (
        GRID_ROW_COUNT * (CELL_SIZE_PIXELS + CELL_GAP_PIXELS) - CELL_GAP_PIXELS
    )

    total_width = CARD_PADDING + DAY_OF_WEEK_LABEL_WIDTH + grid_width + CARD_PADDING
    total_height = (
        CARD_PADDING
        + HEADER_TEXT_HEIGHT
        + MONTH_LABEL_ROW_HEIGHT
        + grid_height
        + LEGEND_TOP_MARGIN
        + LEGEND_ROW_HEIGHT
        + CARD_PADDING
    )
    return total_width, total_height


def add_card_background_to_drawing(drawing, total_width, total_height):
    drawing.add(
        drawing.rect(
            insert=(0, 0),
            size=(total_width, total_height),
            fill=GITHUB_DARK_MODE_CARD_BACKGROUND_COLOR,
            stroke=GITHUB_DARK_MODE_CARD_BORDER_COLOR,
            stroke_width=1,
            rx=6,
            ry=6,
        )
    )


def add_contribution_header_text_to_drawing(
    drawing, total_contributions, grid_area_left_x
):
    header_y = CARD_PADDING + 14
    formatted_contribution_count = f"{total_contributions:,}"
    drawing.add(
        drawing.text(
            f"{formatted_contribution_count} contributions in the last year",
            insert=(grid_area_left_x, header_y),
            fill=GITHUB_DARK_MODE_HEADER_TEXT_COLOR,
            style=build_label_font_style(14),
        )
    )


def add_less_more_legend_to_drawing(drawing, total_width, legend_baseline_y):
    legend_swatch_size = 10
    legend_swatch_gap = 3
    legend_swatch_count = len(GITHUB_DARK_MODE_GREEN_PALETTE)
    more_text_width = 30
    less_text_width = 28

    legend_total_swatches_width = (
        legend_swatch_count * legend_swatch_size
        + (legend_swatch_count - 1) * legend_swatch_gap
    )
    legend_block_width = (
        less_text_width + 4 + legend_total_swatches_width + 4 + more_text_width
    )
    legend_right_edge_x = total_width - CARD_PADDING
    legend_block_start_x = legend_right_edge_x - legend_block_width

    drawing.add(
        drawing.text(
            "Less",
            insert=(legend_block_start_x, legend_baseline_y),
            fill=GITHUB_DARK_MODE_LABEL_TEXT_COLOR,
            style=build_label_font_style(12),
        )
    )

    first_swatch_x = legend_block_start_x + less_text_width + 4
    swatch_top_y = legend_baseline_y - 9
    for swatch_index, swatch_color in enumerate(GITHUB_DARK_MODE_GREEN_PALETTE):
        swatch_x = first_swatch_x + swatch_index * (
            legend_swatch_size + legend_swatch_gap
        )
        drawing.add(
            drawing.rect(
                insert=(swatch_x, swatch_top_y),
                size=(legend_swatch_size, legend_swatch_size),
                fill=swatch_color,
                rx=CELL_BORDER_RADIUS,
                ry=CELL_BORDER_RADIUS,
            )
        )

    more_text_x = first_swatch_x + legend_total_swatches_width + 4
    drawing.add(
        drawing.text(
            "More",
            insert=(more_text_x, legend_baseline_y),
            fill=GITHUB_DARK_MODE_LABEL_TEXT_COLOR,
            style=build_label_font_style(12),
        )
    )


def generate_svg(counter, total_contributions, path="gitlab-graph.svg"):
    total_width, total_height = calculate_total_svg_dimensions()
    drawing = svgwrite.Drawing(path, size=(f"{total_width}px", f"{total_height}px"))

    add_card_background_to_drawing(drawing, total_width, total_height)

    grid_area_left_x = CARD_PADDING + DAY_OF_WEEK_LABEL_WIDTH
    grid_top_y = CARD_PADDING + HEADER_TEXT_HEIGHT + MONTH_LABEL_ROW_HEIGHT

    add_contribution_header_text_to_drawing(
        drawing, total_contributions, grid_area_left_x
    )

    today = datetime.date.today()
    one_year_ago = today - datetime.timedelta(days=365)
    sunday_aligned_start = calculate_sunday_aligned_start_date(one_year_ago)

    month_label_baseline_y = CARD_PADDING + HEADER_TEXT_HEIGHT + 12
    add_month_labels_to_drawing(
        drawing, sunday_aligned_start, grid_area_left_x, month_label_baseline_y
    )

    add_day_of_week_labels_to_drawing(drawing, grid_area_left_x, grid_top_y)

    add_contribution_cells_to_drawing(
        drawing,
        counter,
        sunday_aligned_start,
        one_year_ago,
        today,
        grid_area_left_x,
        grid_top_y,
    )

    grid_height = (
        GRID_ROW_COUNT * (CELL_SIZE_PIXELS + CELL_GAP_PIXELS) - CELL_GAP_PIXELS
    )
    legend_baseline_y = grid_top_y + grid_height + LEGEND_TOP_MARGIN + 14

    add_less_more_legend_to_drawing(drawing, total_width, legend_baseline_y)

    drawing.save()
