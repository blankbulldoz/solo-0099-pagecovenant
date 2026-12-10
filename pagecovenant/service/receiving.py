from ..claims.inspection import view
from ..decision.corroboration import Decision
from ..faults import Refusal
from ..limits import MAX_BATCH
from ..wire.codec import decode
from .intake import binary


def one(value):
    return decode(binary(value))


def review(values):
    if not isinstance(values, list) or not 2 <= len(values) <= 3:
        raise Refusal("source_count", "联审应提供两个或三个原件。")
    items = []
    for index, value in enumerate(values):
        try:
            items.append(one(value))
        except Refusal as error:
            raise Refusal(error.code, f"第 {index + 1} 份原件：{error.detail}", offset=error.offset) from error
    return Decision(items)


def batch(values):
    if not isinstance(values, list) or not 1 <= len(values) <= MAX_BATCH:
        raise Refusal("batch_count", "逐件接收应包含 1–6 个原件。")
    output = []
    for index, value in enumerate(values):
        try:
            output.append({"slot": index, "accepted": True, "inspection": view(one(value))})
        except Refusal as error:
            output.append({"slot": index, "accepted": False, "fault": error.view()})
    return {"results": output}
