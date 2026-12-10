from collections import Counter

from ..claims.rules import integer
from ..faults import Refusal


def _kind(before, after):
    if before.state != after.state:
        return "state"
    if before.payload != after.payload:
        return "bytes"
    if before.generation != after.generation:
        return "generation"
    return "same"


def compare(left, right, start, stop, limit):
    if (left.medium, left.pages) != (right.medium, right.pages):
        raise Refusal("compare_geometry", "只能比较同一介质及页数的两组裁决。")
    limit = integer(limit, 1, 200, "变化限额")
    counts, changes = Counter(), []
    for old, new in zip(left.interval(start, stop), right.interval(start, stop)):
        kind = _kind(old, new)
        counts[kind] += 1
        if kind != "same" and len(changes) < limit:
            changes.append({"page": old.page, "kind": kind, "before": old.view(), "after": new.view()})
    return {"range": [start, stop], "counts": dict(counts), "changes": changes}
