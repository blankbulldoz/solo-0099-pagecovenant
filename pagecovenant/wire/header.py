from ..claims.rules import geometry
from ..faults import Refusal
from ..limits import MAX_CLAIMS
from .layout import HEADER, MARKER


def _word(raw, offset):
    try:
        return raw.rstrip(b"\0").decode("ascii")
    except UnicodeError as error:
        raise Refusal("identifier", "首部标识含非 ASCII 字节。", offset=offset) from error


def read(cursor):
    magic, version, medium, lane, pages, count = cursor.unpack(HEADER)
    if magic != MARKER:
        raise Refusal("magic", "原件不是页契声明流。", offset=0)
    if version not in (1, 2):
        raise Refusal("version", "此版声明流暂不能读取。", offset=4)
    medium, lane, pages = geometry(_word(medium, 5), _word(lane, 17), pages)
    if count > MAX_CLAIMS:
        raise Refusal("claim_count", "声明数超过上限。", offset=31)
    return version, medium, lane, pages, count


def write(witness, version):
    geometry(witness.medium, witness.lane, witness.pages)
    if type(version) is not int or version not in (1, 2):
        raise Refusal("version", "可生成版本 1 或版本 2。")
    if len(witness.claims) > MAX_CLAIMS:
        raise Refusal("claim_count", "声明数超过上限。")
    return HEADER.pack(MARKER, version, witness.medium.encode(), witness.lane.encode(),
                       witness.pages, len(witness.claims))
