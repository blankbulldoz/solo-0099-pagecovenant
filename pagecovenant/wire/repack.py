from ..faults import Refusal
from .codec import encode


def convert(received, version, storage):
    if not isinstance(storage, str) or storage not in ("compact", "raw"):
        raise Refusal("storage", "请选择原样或紧凑存法。")
    if type(version) is int and version == 1 and storage == "compact":
        raise Refusal("storage_version", "旧版只接受原样存法。")
    return encode(received.witness, version, prefer_runs=storage == "compact")
