import re

from ..faults import Refusal
from ..limits import MAX_CLAIMS, PAGE_BYTES
from .model import Action, Claim, Witness
from .rules import geometry, integer


def parse(document):
    medium, lane, pages = geometry(document.get("medium"), document.get("lane"), document.get("pages"))
    rows = document.get("claims")
    if not isinstance(rows, list) or len(rows) > MAX_CLAIMS:
        raise Refusal("claims", "声明应为不超过 8192 条的列表。")
    claims = []
    for row in rows:
        if not isinstance(row, list) or len(row) not in (3, 4):
            raise Refusal("draft_row", "声明行应包含页号、代次、动作及写入所需的字节。")
        page = integer(row[0], 0, pages - 1, "页号")
        generation = integer(row[1], 1, 0xffffffff, "代次")
        action = integer(row[2], 1, 3, "动作")
        payload = b""
        if action == Action.WRITE:
            if len(row) != 4 or not isinstance(row[3], str) or not re.fullmatch(
                rf"[0-9a-fA-F]{{{2 * PAGE_BYTES}}}", row[3]
            ):
                raise Refusal("draft_bytes", "写入声明应包含 128 位十六进制字符。")
            payload = bytes.fromhex(row[3])
        elif len(row) != 3:
            raise Refusal("draft_bytes", "置零和撤页的声明不携带字节。")
        claims.append(Claim(page, generation, Action(action), payload))
    return Witness(medium, lane, pages, tuple(claims))


def view(witness):
    rows = []
    for claim in witness.claims:
        row = [claim.page, claim.generation, int(claim.action)]
        if claim.action == Action.WRITE:
            row.append(claim.payload.hex())
        rows.append(row)
    return {"medium": witness.medium, "lane": witness.lane, "pages": witness.pages, "claims": rows}
