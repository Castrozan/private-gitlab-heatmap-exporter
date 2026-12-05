import datetime
from collections import Counter

GITLAB_EVENTS_OFFSET_PAGINATION_LIMIT = 10_000
ONE_DAY = datetime.timedelta(days=1)


def list_push_events_between_exclusive_dates(gl, after_date, before_date):
    events = gl.events.list(
        action="pushed",
        after=after_date.isoformat(),
        before=before_date.isoformat(),
        sort="asc",
        per_page=100,
        get_all=True,
    )
    if len(events) < GITLAB_EVENTS_OFFSET_PAGINATION_LIMIT:
        return events
    window_day_count = (before_date - after_date).days - 1
    if window_day_count <= 1:
        raise RuntimeError(
            f"GitLab truncates push events on {after_date + ONE_DAY} at "
            f"{GITLAB_EVENTS_OFFSET_PAGINATION_LIMIT} events"
        )
    middle_date = after_date + datetime.timedelta(days=(window_day_count + 1) // 2)
    return list_push_events_between_exclusive_dates(
        gl, after_date, middle_date + ONE_DAY
    ) + list_push_events_between_exclusive_dates(gl, middle_date, before_date)


def get_contribution_dates(gl):
    gl.auth()

    today = datetime.datetime.utcnow().date()
    since = today - datetime.timedelta(days=365)

    events = list_push_events_between_exclusive_dates(gl, since, today + ONE_DAY)

    return Counter(event.created_at[:10] for event in events)
