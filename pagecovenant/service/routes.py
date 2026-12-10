from pathlib import Path

from .. import examples
from ..faults import Refusal
from . import actions
from .responses import Reply, attachment, structured

API = "/pagecovenant/api/"
WEB = Path(__file__).resolve().parents[2] / "web"
POST = {API + name: getattr(actions, name) for name in (
    "author", "inspect", "trace", "adjudicate", "extract", "compare", "reseal", "issue", "verify", "receive"
)}
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/desk.css": ("desk.css", "text/css; charset=utf-8"),
    "/desk.js": ("desk.js", "text/javascript; charset=utf-8"),
    "/inputs.js": ("inputs.js", "text/javascript; charset=utf-8"),
    "/results.js": ("results.js", "text/javascript; charset=utf-8"),
}


def get(path):
    if path in ASSETS:
        filename, kind = ASSETS[path]
        return Reply((WEB / filename).read_bytes(), kind)
    if path == API + "health":
        return structured({"ready": True})
    if path == API + "examples":
        return structured(examples.LABELS)
    if path == API + "example-draft":
        return structured(examples.draft())
    if path.startswith(API + "examples/"):
        key = path.removeprefix(API + "examples/")
        if key in examples.LABELS:
            return attachment(examples.sample(key), key + ".pcv")
    raise Refusal("route", "找不到此入口。", status=404)
