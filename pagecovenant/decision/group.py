from ..faults import Refusal


def normalize(items):
    if not 2 <= len(items) <= 3:
        raise Refusal("source_count", "联审应包含两个或三个独立来源。")
    first = items[0].witness
    lanes = set()
    for item in items:
        current = item.witness
        if (current.medium, current.pages) != (first.medium, first.pages):
            raise Refusal("group_geometry", "联审原件必须对应同一介质和页数。")
        if current.lane in lanes:
            raise Refusal("duplicate_lane", "同一来源只能在一次联审中出现一次。")
        lanes.add(current.lane)
    return tuple(sorted(items, key=lambda item: item.witness.lane))
