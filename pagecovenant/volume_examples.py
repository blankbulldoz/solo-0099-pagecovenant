"""Deterministic synthetic media spanning the full supported page count."""
from .claims.model import Action, Claim, Witness
from .limits import MAX_PAGES, PAGE_BYTES

VOLUME_LABELS = {
    "full-a": "整介质 · 甲旧封装", "full-b": "整介质 · 乙当前",
    "full-c": "整介质 · 丙不同意见", "full-revision": "整介质 · 乙新代次",
    "full-align": "整介质 · 丙收敛", "full-short": "整介质 · 封尾截断",
}


def volume(key):
    lane = {"full-a": "VALE-A", "full-b": "VALE-B", "full-revision": "VALE-B",
            "full-c": "VALE-C", "full-align": "VALE-C"}[key]
    claims = []
    for page in range(MAX_PAGES):
        change = key == "full-revision" and page >= MAX_PAGES - 8
        dissent = key == "full-c" and page % 53 == 0
        value = (page + int(dissent)) % 256
        generation = 2 if change else 1
        if value == 0 and lane == "VALE-B" and not change:
            claims.append(Claim(page, generation, Action.ZERO))
        else:
            claims.append(Claim(page, generation, Action.WRITE, bytes([value]) * PAGE_BYTES))
    return Witness("VALE-41", lane, MAX_PAGES, tuple(claims))
