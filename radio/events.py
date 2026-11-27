import csv, math
from collections import defaultdict
from datetime import date
from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    name: str
    collection: str
    available: date
    tags: frozenset


def rows(path, fields):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        data = csv.DictReader(stream, strict=True)
        if data.fieldnames != fields.split():
            raise ValueError(f"{path}: expected {fields}")
        for row in data:
            if None in row or not all(v and v.strip() for v in row.values()):
                raise ValueError(f"{path}:{data.line_num} missing value")
            yield row


def catalog(path):
    items = {}
    for row in rows(path, "id name collection available tags"):
        key = row["id"]
        if key in items:
            raise ValueError(f"duplicate recording {key}")
        items[key] = Item(
            row["name"],
            row["collection"],
            date.fromisoformat(row["available"]),
            frozenset(row["tags"].casefold().split()),
        )
    return items


def snapshots(path, items, day, horizon=14, min_seconds=30):
    if horizon < 1 or min_seconds < 0:
        raise ValueError("invalid test window or listen duration")
    history = defaultdict(set)
    targets = defaultdict(set)
    unavailable = 0
    for row in rows(path, "day listener recording seconds"):
        when = date.fromisoformat(row["day"])
        key = row["recording"]
        user = row["listener"]
        seconds = float(row["seconds"])
        if (
            key not in items
            or not math.isfinite(seconds)
            or seconds < 0
            or when < items[key].available
        ):
            raise ValueError("unknown recording, impossible play date or duration")
        if seconds < min_seconds:
            continue
        if when < day:
            history[user].add(key)
        elif (when - day).days < horizon:
            # Count a listener even when all of their plays are later releases.
            targets.setdefault(user, set())
            if items[key].available <= day:
                targets[user].add(key)
            else:
                unavailable += 1
    return (
        dict(history),
        {u: t - history.get(u, set()) for u, t in targets.items()},
        unavailable,
    )
