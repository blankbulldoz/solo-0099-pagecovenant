from .claims.draft import view
from .claims.model import Action, Claim, Witness
from .limits import PAGE_BYTES
from .volume_examples import VOLUME_LABELS, volume
from .wire.codec import encode
from .wire.integrity import seal_record, seal_stream
from .wire.layout import CLAIM, HEADER, MARKER, RECORD

MEDIUM = "TALUS-17"


def _write(page, generation, char):
    return Claim(page, generation, Action.WRITE, char * PAGE_BYTES)


def witness(key):
    north = (_write(0, 1, b"K"), _write(1, 5, b"\0"), _write(2, 2, b"A"),
             Claim(3, 4, Action.WITHDRAW), _write(4, 2, b"M"), _write(6, 9, b"D"),
             _write(0, 2, b"P"))
    east = (_write(0, 2, b"P"), Claim(1, 5, Action.ZERO), _write(2, 3, b"B"),
            Claim(3, 4, Action.WITHDRAW), _write(4, 2, b"N"), _write(6, 8, b"C"))
    west = (_write(0, 2, b"O"), _write(1, 5, b"\0"), _write(2, 3, b"B"),
            _write(4, 2, b"M"), _write(6, 9, b"D"))
    lane, rows = {
        "north": ("RIDGE-A", north), "east": ("RIDGE-B", east), "west": ("RIDGE-C", west),
        "north-v1": ("RIDGE-A", north),
        "east-next": ("RIDGE-B", east + (_write(0, 3, b"P"),)),
        "west-aligned": ("RIDGE-C", (_write(0, 2, b"P"), *west[1:])),
        "other": ("RIDGE-Z", north),
    }[key]
    return Witness("TALUS-99" if key == "other" else MEDIUM, lane, 8, rows)


def _bad_run():
    head = HEADER.pack(MARKER, 2, MEDIUM.encode(), b"RIDGE-X", 8, 1)
    row = CLAIM.pack(RECORD, 0, 1, Action.WRITE, 1, 4) + bytes((63, 17, 2, 17))
    body = head + seal_record(row)
    return body + seal_stream(body)


LABELS = {"north": "岭甲 · 当前", "east": "岭乙 · 当前", "west": "岭丙 · 当前",
          "north-v1": "岭甲 · 旧版原样", "east-next": "岭乙 · 后续代次",
          "west-aligned": "岭丙 · 一致读数", "other": "异介质 · 对照",
          "truncated": "封尾截断", "invalid-run": "内层游程越界", "bad-magic": "坏魔数",
          **VOLUME_LABELS}


def sample(key):
    if key == "full-short":
        return sample("full-b")[:-7]
    if key in VOLUME_LABELS:
        return encode(volume(key), 1 if key == "full-a" else 2)
    if key == "invalid-run":
        return _bad_run()
    if key == "truncated":
        return sample("north")[:-7]
    if key == "bad-magic":
        return b"X" + sample("north")[1:]
    return encode(witness(key), 1 if key == "north-v1" else 2)


def draft():
    return {**view(witness("north")), "version": 2}
