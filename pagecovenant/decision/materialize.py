from hashlib import sha256
import json

from ..faults import Refusal


def collect(decision, start, stop):
    result = bytearray()
    evidence = sha256(b"pagecovenant-evidence\0")
    for verdict in decision.interval(start, stop):
        if verdict.state != "readable":
            raise Refusal("unreadable", f"第 {verdict.page} 页尚无可交接字节。")
        result.extend(verdict.payload)
        row = json.dumps(verdict.view(), sort_keys=True, separators=(",", ":"))
        evidence.update(row.encode("ascii") + b"\n")
    return bytes(result), evidence.hexdigest()
