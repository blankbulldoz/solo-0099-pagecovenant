from hashlib import sha256
from zlib import crc32

from ..faults import Refusal
from .layout import CHECK, ENDING, TRAILER


def check_record(cursor, start):
    end = cursor.at
    expected, = cursor.unpack(CHECK)
    if expected != crc32(cursor.raw[start:end]):
        raise Refusal("record_check", "声明校验不匹配。", offset=end)


def seal_record(record):
    return record + CHECK.pack(crc32(record))


def check_trailer(cursor):
    start = cursor.at
    marker, digest = cursor.unpack(TRAILER)
    if marker != ENDING or digest != sha256(cursor.raw[:start]).digest():
        raise Refusal("seal", "整流封尾不匹配。", offset=start)
    cursor.finish()


def seal_stream(body):
    return TRAILER.pack(ENDING, sha256(body).digest())
