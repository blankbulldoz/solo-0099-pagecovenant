from base64 import b64decode
from binascii import Error
import json

from ..faults import Refusal
from ..limits import MAX_REQUEST, MAX_WIRE


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate member")
    return result


def _constant(_):
    raise ValueError("non-JSON constant")


def document(handler):
    if handler.headers.get_content_type() != "application/json":
        raise Refusal("media_type", "请求正文应为 JSON。", status=415)
    lengths = handler.headers.get_all("Content-Length", [])
    if len(lengths) != 1 or handler.headers.get("Transfer-Encoding") is not None:
        raise Refusal("content_length", "请求应有唯一确定的正文长度。", status=411)
    value = lengths[0]
    if not value.isascii() or not value.isdecimal() or len(value) > 10:
        raise Refusal("content_length", "正文长度无效。", status=400)
    length = int(value)
    if not 1 <= length <= MAX_REQUEST:
        raise Refusal("request_limit", "请求正文超出接件容量。", status=413)
    try:
        body = handler.rfile.read(length)
    except TimeoutError as error:
        raise Refusal("read_timeout", "接件超时。", status=408) from error
    if len(body) != length:
        raise Refusal("short_request", "请求正文未接收完整。", status=400)
    try:
        result = json.loads(body.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise Refusal("json", "请求正文不是可用的 JSON。", status=400) from error
    if not isinstance(result, dict):
        raise Refusal("object", "请求正文应为一个 JSON 对象。", status=400)
    return result


def binary(value):
    if not isinstance(value, str) or len(value) > 4 * ((MAX_WIRE + 2) // 3):
        raise Refusal("wire_input", "原件应为容量以内的 Base64 字符串。")
    try:
        raw = b64decode(value, validate=True)
    except (Error, ValueError) as error:
        raise Refusal("base64", "原件的 Base64 字符串无效。") from error
    if len(raw) > MAX_WIRE:
        raise Refusal("wire_limit", "原件超过字节上限。")
    return raw
