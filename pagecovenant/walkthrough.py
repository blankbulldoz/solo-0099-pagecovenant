"""Bounded examples through the same HTTP entry as the browser."""
import argparse
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .service.capacity import BoundedServer
from .service.server import Handler

API = "/pagecovenant/api/"


def b64(raw):
    return b64encode(raw).decode("ascii")


class Desk:
    def __enter__(self):
        self.server = BoundedServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        self.worker = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        self.worker.start()
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()

    def response(self, path, value=None):
        request = Request(self.url + path)
        if value is not None:
            request = Request(request.full_url, json.dumps(value).encode(), {"Content-Type": "application/json"})
        try:
            response = urlopen(request, timeout=10)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.headers, response.read()

    def get(self, path):
        status, _, raw = self.response(path)
        assert status == 200, (status, raw)
        return raw

    def post(self, operation, value, expected=200):
        status, headers, raw = self.response(API + operation, value)
        assert status == expected, (operation, status, raw[:400])
        if headers.get_content_type() == "application/json":
            assert not headers.get("Content-Disposition")
            return json.loads(raw)
        assert headers.get("Content-Disposition", "").startswith("attachment;")
        return raw

    def wires(self, *keys):
        return [b64(self.get(API + "examples/" + key)) for key in keys]

    def group(self):
        return {"inputs": self.wires("north", "east", "west"), "start": 0, "stop": 3}


def author(desk):
    draft = json.loads(desk.get(API + "example-draft"))
    raw = desk.post("author", draft)
    assert desk.post("inspect", {"wire": b64(raw)})["claims"] == 7
    draft["claims"].append(draft["claims"][0])
    assert desk.post("author", draft, 422)["fault"]["code"] == "generation_order"


def inspect(desk):
    old, new, bad, short, magic = desk.wires("north-v1", "north", "invalid-run", "truncated", "bad-magic")
    previous, current = [desk.post("inspect", {"wire": wire}) for wire in (old, new)]
    assert previous["semantic"] == current["semantic"] and previous["identity"] != current["identity"]
    for wire, code in [(bad, "run_extent"), (short, "truncated"), (magic, "magic")]:
        assert desk.post("inspect", {"wire": wire}, 422)["fault"]["code"] == code


def trace(desk):
    wire, = desk.wires("north")
    history = desk.post("trace", {"wire": wire, "page": 0})
    assert [row["generation"] for row in history["claims"]] == [2, 1]
    assert history["claims"][1]["offset"] < history["claims"][0]["offset"]
    assert desk.post("trace", {"wire": wire, "page": 5}, 404)["fault"]["code"] == "unseen"


def adjudicate(desk):
    case = desk.group()
    result = desk.post("adjudicate", {**case, "stop": 8})
    assert result["counts"] == {"readable": 5, "released": 1, "unseen": 2}
    assert len(result["verdicts"][0]["choices"]) == 2
    assert desk.post("adjudicate", {**case, "inputs": desk.wires("north", "east"), "stop": 8})["counts"] == {
        "readable": 2, "pending": 2, "conflict": 1, "released": 1, "unseen": 2}
    assert desk.post("adjudicate", {"inputs": desk.wires("north", "north-v1")}, 422)["fault"]["code"] == "duplicate_lane"


def extract(desk):
    case = desk.group()
    assert desk.post("extract", case) == b"P" * 64 + bytes(64) + b"B" * 64
    assert desk.post("extract", {**case, "stop": 4}, 422)["fault"]["code"] == "unreadable"


def compare(desk):
    case = desk.group()
    case["against"] = desk.wires("north", "east-next", "west-aligned")
    result = desk.post("compare", case)
    assert result["counts"] == {"state": 1, "same": 2} and result["changes"][0]["page"] == 0
    case["against"] = desk.wires("north", "other")
    assert desk.post("compare", case, 422)["fault"]["code"] == "group_geometry"


def reseal(desk):
    wire, = desk.wires("north")
    raw = desk.post("reseal", {"wire": wire, "version": 1, "storage": "raw"})
    assert b64(raw) == desk.wires("north-v1")[0]
    assert desk.post("reseal", {"wire": wire, "version": 1}, 422)["fault"]["code"] == "storage_version"


def issue(desk):
    case = desk.group()
    result = desk.post("issue", case)
    assert result["bytes"] == 192 and len(result["inputs"]) == 3 and len(result["evidence"]) == 64
    assert desk.post("issue", {**case, "stop": 4}, 422)["fault"]["code"] == "unreadable"


def verify(desk):
    case = desk.group()
    cert = desk.post("issue", case)
    assert desk.post("verify", {"inputs": case["inputs"][::-1], "certificate": cert})["verified"]
    assert desk.post("verify", {"inputs": desk.wires("north-v1", "east", "west"), "certificate": cert},
                     422)["fault"]["code"] == "certificate_mismatch"


def receive(desk):
    inputs = desk.wires("north-v1", "invalid-run", "truncated", "west")
    with ThreadPoolExecutor(max_workers=2) as workers:
        healthy = workers.submit(desk.post, "inspect", {"wire": inputs[-1]})
        result = desk.post("receive", {"inputs": inputs})["results"]
        assert healthy.result()["lane"] == "RIDGE-C"
    assert [row["accepted"] for row in result] == [True, False, False, True]
    assert result[1]["fault"]["code"] == "run_extent"
    assert desk.post("receive", {"inputs": []}, 422)["fault"]["code"] == "batch_count"


CHECKS = {func.__name__: func for func in (
    author, inspect, trace, adjudicate, extract, compare, reseal, issue, verify, receive
)}


def main():
    parser = argparse.ArgumentParser(description="执行有界的页契工作流")
    parser.add_argument("workflow", choices=["all", *CHECKS])
    args = parser.parse_args()
    with Desk() as desk:
        assert "扇页证据联审" in desk.get("/").decode()
        assert "renderDecision" in desk.get("/desk.js").decode()
        for name in CHECKS if args.workflow == "all" else [args.workflow]:
            CHECKS[name](desk)
            print(f"{name}: 正常与拒绝路径已核对")


if __name__ == "__main__":
    main()
