import argparse
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit

from ..faults import Refusal
from .capacity import BoundedServer
from .intake import document
from .responses import structured
from .routes import POST, get


class Handler(BaseHTTPRequestHandler):
    server_version = "Pagecovenant"
    sys_version = ""

    def _send(self, action):
        try:
            response = action()
        except Refusal as error:
            response = structured({"fault": error.view()}, error.status)
        response.send(self)

    def _path(self):
        try:
            return urlsplit(self.path).path
        except ValueError as error:
            raise Refusal("route", "请求地址无效。", status=400) from error

    def do_GET(self):
        self._send(lambda: get(self._path()))

    def do_POST(self):
        def apply_route():
            action = POST.get(self._path())
            if action is None:
                raise Refusal("route", "找不到此入口。", status=404)
            return action(document(self))
        self._send(apply_route)

    def log_message(self, *_):
        pass


def main():
    parser = argparse.ArgumentParser(description="启动页契页面和联审接口")
    parser.add_argument("--port", default=8769, type=int)
    args = parser.parse_args()
    with BoundedServer(("127.0.0.1", args.port), Handler) as server:
        print(f"页契已就绪 http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
