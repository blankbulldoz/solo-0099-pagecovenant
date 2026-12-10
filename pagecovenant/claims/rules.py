import re

from ..faults import Refusal
from ..limits import MAX_PAGES, PAGE_BYTES
from .model import Action

IDENTIFIER = re.compile(r"[A-Z][A-Z0-9-]{0,11}")


def name(value):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise Refusal("identifier", "介质和来源应使用 1–12 位大写标识。")
    return value


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise Refusal("range", f"{label}应为 {low}–{high} 的整数。")
    return value


def geometry(medium, lane, pages):
    return name(medium), name(lane), integer(pages, 1, MAX_PAGES, "介质页数")


class Sequence:
    def __init__(self, pages):
        self.pages = pages
        self.latest = {}

    def append(self, row, offset=None):
        if not 0 <= row.page < self.pages or row.generation == 0:
            raise Refusal("coordinate", "页号或代次超出声明范围。", offset=offset)
        if self.latest.get(row.page, 0) >= row.generation:
            raise Refusal("generation_order", "同一来源的页代次必须递增。", offset=offset)
        length = PAGE_BYTES if row.action == Action.WRITE else 0
        if len(row.payload) != length:
            raise Refusal("claim_size", "动作与字节数量不一致。", offset=offset)
        self.latest[row.page] = row.generation
