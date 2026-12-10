from hashlib import sha256

from ..faults import Refusal
from .materialize import collect
from .window import selection


def issue(decision, start, stop):
    raw, evidence = collect(decision, start, stop)
    return {"schema": "pcv-release-1", "medium": decision.medium, "start": start, "stop": stop,
            "bytes": len(raw), "payload": sha256(raw).hexdigest(), "evidence": evidence,
            "inputs": [{"lane": item.witness.lane, "identity": item.identity} for item in decision.inputs]}


def verify(decision, certificate):
    if not isinstance(certificate, dict) or certificate.get("schema") != "pcv-release-1":
        raise Refusal("certificate_format", "凭证格式不受支持。")
    start, stop = selection(certificate, decision.pages)
    expected = issue(decision, start, stop)
    if certificate != expected or any(type(certificate.get(key)) is not int for key in ("start", "stop", "bytes")):
        raise Refusal("certificate_mismatch", "凭证与当前原件或交接范围不符。")
    return {"verified": True, **expected}
