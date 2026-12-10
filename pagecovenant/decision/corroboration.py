from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256

from ..claims.history import latest
from .group import normalize


@dataclass(frozen=True, slots=True)
class Verdict:
    page: int
    generation: int
    state: str
    payload: bytes | None
    alternatives: tuple

    def view(self):
        return {"page": self.page, "generation": self.generation, "state": self.state,
                "choices": [{"kind": "withdraw" if content is None else "bytes",
                             "digest": sha256(content).hexdigest() if content is not None else None,
                             "lanes": list(lanes)} for content, lanes in self.alternatives]}


def resolve_page(page, observations):
    current = [(lane, table[page]) for lane, table in observations if page in table]
    if not current:
        return Verdict(page, 0, "unseen", None, ())
    generation = max(row.generation for _, row in current)
    choices = defaultdict(list)
    for lane, row in current:
        if row.generation == generation:
            choices[row.content()].append(lane)
    alternatives = tuple((content, tuple(lanes)) for content, lanes in choices.items())
    for content, lanes in alternatives:
        if len(lanes) >= 2:
            return Verdict(page, generation, "released" if content is None else "readable", content, alternatives)
    return Verdict(page, generation, "conflict" if len(alternatives) > 1 else "pending", None, alternatives)


class Decision:
    def __init__(self, items):
        self.inputs = normalize(items)
        self.medium = self.inputs[0].witness.medium
        self.pages = self.inputs[0].witness.pages
        self.observations = [(item.witness.lane, latest(item.witness)) for item in self.inputs]

    def interval(self, start, stop):
        return (resolve_page(page, self.observations) for page in range(start, stop))
