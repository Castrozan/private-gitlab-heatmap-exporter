import assert from "node:assert/strict";
import test from "node:test";
import {
  MINIMUM_MONTH_LABEL_SPACING_COLUMNS,
  monthLabelColumns,
} from "./snake_calendar.mjs";

function weekStart(firstWeek, column) {
  const date = new Date(firstWeek);
  date.setDate(date.getDate() + column * 7);
  return date;
}

test("a calendar ending in December labels its second November without crowding the first column", () => {
  const labels = monthLabelColumns(new Date(2025, 10, 30), 53);

  assert.deepEqual(labels.at(0), { column: 1, month: "Dec" });
  assert.deepEqual(labels.at(-1), { column: 48, month: "Nov" });
});

test("every first week of a month is labeled and labels never crowd each other", () => {
  for (
    let firstWeek = new Date(2024, 0, 7);
    firstWeek < new Date(2032, 0, 1);
    firstWeek.setDate(firstWeek.getDate() + 7)
  ) {
    const monthStartColumns = Array.from(
      { length: 53 },
      (_, column) => column,
    ).filter((column) => weekStart(firstWeek, column).getDate() <= 7);
    const labels = monthLabelColumns(firstWeek, 53);
    const columns = labels.map(({ column }) => column);

    assert.deepEqual(
      columns.filter((column) => column !== 0),
      monthStartColumns.filter((column) => column !== 0),
    );
    assert.equal(
      columns.includes(0),
      monthStartColumns[0] === 0 ||
        monthStartColumns[0] >= MINIMUM_MONTH_LABEL_SPACING_COLUMNS,
    );
    for (let index = 1; index < columns.length; index++) {
      assert.ok(
        columns[index] - columns[index - 1] >=
          MINIMUM_MONTH_LABEL_SPACING_COLUMNS,
      );
    }
    for (const { column, month } of labels) {
      assert.equal(
        month,
        weekStart(firstWeek, column).toLocaleDateString("en-US", {
          month: "short",
        }),
      );
    }
  }
});
