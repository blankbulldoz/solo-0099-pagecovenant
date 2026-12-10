from hashlib import sha256
from struct import Struct

CLAIM_ID = Struct(">HIB")


def semantic_identity(witness):
    digest = sha256(b"pagecovenant-witness\0")
    digest.update(witness.medium.encode() + b"\0" + witness.lane.encode() + b"\0")
    digest.update(witness.pages.to_bytes(2, "big"))
    for row in witness.claims:
        digest.update(CLAIM_ID.pack(row.page, row.generation, row.action))
        digest.update(row.payload)
    return digest.hexdigest()
