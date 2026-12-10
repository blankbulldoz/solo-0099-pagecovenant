from ..claims.model import Action, Claim, Mark
from ..faults import Refusal
from ..limits import PAGE_BYTES
from .integrity import check_record, seal_record
from .layout import CLAIM, RECORD
from .runs import pack_runs, unpack_runs


def read(cursor, version):
    start = cursor.at
    marker, page, generation, opcode, encoding, length = cursor.unpack(CLAIM)
    if marker != RECORD:
        raise Refusal("record_magic", "声明标记不匹配。", offset=start)
    try:
        action = Action(opcode)
    except ValueError as error:
        raise Refusal("action", "未识别的页动作。", offset=start + 8) from error
    if encoding not in (0, 1) or (encoding and (version == 1 or action != Action.WRITE)):
        raise Refusal("encoding", "当前动作或版本不支持这种存法。", offset=start + 9)
    if length > 2 * PAGE_BYTES:
        raise Refusal("stored_length", "页负载超过线级上限。", offset=start + 10)
    offset = cursor.at
    stored = cursor.take(length)
    check_record(cursor, start)
    payload = unpack_runs(stored, offset) if encoding else bytes(stored)
    return Claim(page, generation, action, payload), Mark(start, cursor.at - start, encoding)


def write(claim, version, prefer_runs):
    stored = claim.payload
    encoding = 0
    if version == 2 and prefer_runs and claim.action == Action.WRITE:
        compact = pack_runs(stored)
        if len(compact) < len(stored):
            stored, encoding = compact, 1
    head = CLAIM.pack(RECORD, claim.page, claim.generation, claim.action, encoding, len(stored))
    return seal_record(head + stored)
