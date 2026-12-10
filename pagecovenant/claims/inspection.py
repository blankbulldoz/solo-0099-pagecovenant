from collections import Counter

from .history import LABELS


def view(received):
    witness = received.witness
    actions = Counter(LABELS[item.action] for item in witness.claims)
    return {"version": received.version, "medium": witness.medium, "lane": witness.lane,
            "pages": witness.pages, "claims": len(witness.claims), "actions": dict(actions),
            "encoded_runs": sum(mark.encoding for mark in received.marks),
            "wire_bytes": received.wire_bytes, "identity": received.identity,
            "semantic": received.semantic}
