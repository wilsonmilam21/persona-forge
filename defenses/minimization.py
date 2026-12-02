from __future__ import annotations

from copy import deepcopy
from datetime import datetime


def _coarsen_timestamp(value):
    if not value or not isinstance(value, str):
        return value
    try:
        return datetime.fromisoformat(value).date().isoformat()
    except ValueError:
        return value


def minimize_profile(record):
    out = deepcopy(record)
    out["display_name"] = None
    out["bio"] = ""
    out["location"] = None
    out["post_count"] = None
    out["follower_count"] = None
    out["following_count"] = None
    join_date = out.get("join_date")
    if isinstance(join_date, str) and len(join_date) >= 4:
        out["join_date"] = join_date[:4]
    return out


def minimize_post(record):
    out = deepcopy(record)
    out["timestamp"] = _coarsen_timestamp(out.get("timestamp"))
    out["hashtags"] = []
    out["mentions"] = []
    out["like_count"] = None
    out["repost_count"] = None
    out["client"] = None
    out["geotag"] = None
    out["thread_id"] = None
    out["parent_id"] = None
    return out


def minimize_record(record):
    if record.get("record_type") == "profile":
        return minimize_profile(record)
    if record.get("record_type") == "post":
        return minimize_post(record)
    return deepcopy(record)
