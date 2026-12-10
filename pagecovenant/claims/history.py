from ..faults import Refusal
from .model import Action
from .rules import integer

LABELS = {Action.WRITE: "写入", Action.ZERO: "置零", Action.WITHDRAW: "撤页"}


def trace(received, page, limit):
    page = integer(page, 0, received.witness.pages - 1, "页号")
    limit = integer(limit, 1, 200, "历史限额")
    matches = [(item, mark) for item, mark in zip(received.witness.claims, received.marks)
               if item.page == page]
    if not matches:
        raise Refusal("unseen", "该来源没有该页的声明。", status=404)
    return {"lane": received.witness.lane, "page": page, "total": len(matches), "claims": [
        {"generation": row.generation, "action": LABELS[row.action], "bytes": row.payload.hex(),
         "offset": mark.offset, "wire_bytes": mark.wire_bytes, "encoding": mark.encoding}
        for row, mark in reversed(matches[-limit:])
    ]}


def latest(witness):
    return {row.page: row for row in witness.claims}
