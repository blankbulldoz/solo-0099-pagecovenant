from collections import Counter

from ..claims.rules import integer
from ..faults import Refusal

STATES = frozenset({"readable", "released", "pending", "conflict", "unseen"})


def selection(document, total):
    start = integer(document.get("start", 0), 0, total - 1, "起页")
    stop = integer(document.get("stop", total), start + 1, total, "止页")
    return start, stop


def view(decision, start, stop, *, limit, state):
    limit = integer(limit, 1, 200, "展示限额")
    if state is not None and (not isinstance(state, str) or state not in STATES):
        raise Refusal("state", "未知的裁决状态。")
    counts, output = Counter(), []
    for verdict in decision.interval(start, stop):
        counts[verdict.state] += 1
        if len(output) < limit and (state is None or state == verdict.state):
            output.append(verdict.view())
    return {"medium": decision.medium, "pages": decision.pages,
            "sources": [item.witness.lane for item in decision.inputs],
            "range": [start, stop], "counts": dict(counts), "verdicts": output}
