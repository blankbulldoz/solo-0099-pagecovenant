from hashlib import sha256

from ..claims.identity import semantic_identity
from ..claims.model import Received, Witness
from ..claims.rules import Sequence
from ..faults import Refusal
from ..limits import MAX_WIRE
from . import frame, header
from .cursor import Cursor
from .integrity import check_trailer, seal_stream


def decode(raw):
    if len(raw) > MAX_WIRE:
        raise Refusal("wire_limit", "原件超过字节上限。")
    cursor = Cursor(raw)
    version, medium, lane, pages, count = header.read(cursor)
    sequence = Sequence(pages)
    claims, marks = [], []
    for _ in range(count):
        claim, mark = frame.read(cursor, version)
        sequence.append(claim, mark.offset)
        claims.append(claim)
        marks.append(mark)
    check_trailer(cursor)
    witness = Witness(medium, lane, pages, tuple(claims))
    return Received(witness, version, sha256(raw).hexdigest(), semantic_identity(witness),
                    tuple(marks), len(raw))


def encode(witness, version=2, *, prefer_runs=True):
    body = bytearray(header.write(witness, version))
    sequence = Sequence(witness.pages)
    for claim in witness.claims:
        sequence.append(claim)
        body.extend(frame.write(claim, version, prefer_runs))
    body.extend(seal_stream(body))
    raw = bytes(body)
    if decode(raw).witness != witness:
        raise RuntimeError("encoded witness changed semantics")
    return raw
