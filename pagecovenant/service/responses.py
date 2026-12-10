from dataclasses import dataclass
import json


@dataclass(frozen=True, slots=True)
class Reply:
    content: bytes
    kind: str
    status: int = 200
    filename: str | None = None

    def send(self, handler):
        handler.send_response(self.status)
        handler.send_header("Content-Type", self.kind)
        handler.send_header("Content-Length", str(len(self.content)))
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("X-Content-Type-Options", "nosniff")
        if self.filename:
            handler.send_header("Content-Disposition", f'attachment; filename="{self.filename}"')
        handler.end_headers()
        handler.wfile.write(self.content)


def structured(value, status=200, filename=None):
    content = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    return Reply(content, "application/json; charset=utf-8", status, filename)


def attachment(raw, filename):
    return Reply(raw, "application/octet-stream", filename=filename)
