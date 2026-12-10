from itertools import groupby

from ..faults import Refusal
from ..limits import PAGE_BYTES


def unpack_runs(stored, offset):
    if not stored or len(stored) % 2:
        raise Refusal("run_pair", "游程项不完整。", offset=offset + len(stored))
    result = bytearray()
    for index in range(0, len(stored), 2):
        length, value = stored[index:index + 2]
        if length == 0 or len(result) + length > PAGE_BYTES:
            raise Refusal("run_extent", "游程越过扇页边界。", offset=offset + index)
        result.extend(bytes((value,)) * length)
    if len(result) != PAGE_BYTES:
        raise Refusal("run_extent", "游程未覆盖完整扇页。", offset=offset + len(stored))
    return bytes(result)


def pack_runs(raw):
    return bytes(part for value, group in groupby(raw) for part in (sum(1 for _ in group), value))
