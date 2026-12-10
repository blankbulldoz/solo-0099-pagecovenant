from http.server import HTTPServer
from threading import BoundedSemaphore, Thread

from ..limits import HTTP_SLOTS, READ_TIMEOUT

BUSY = (b"HTTP/1.0 503 Service Unavailable\r\nConnection: close\r\n"
        b"Content-Type: application/json\r\nContent-Length: 15\r\n\r\n{\"code\":\"busy\"}")


class BoundedServer(HTTPServer):
    def __init__(self, address, handler):
        self.slots = BoundedSemaphore(HTTP_SLOTS)
        super().__init__(address, handler)

    def process_request(self, request, address):
        if not self.slots.acquire(blocking=False):
            try:
                request.settimeout(0.1)
                request.sendall(BUSY)
            except OSError:
                pass
            finally:
                self.shutdown_request(request)
            return
        request.settimeout(READ_TIMEOUT)
        worker = Thread(target=self._serve, args=(request, address), daemon=True)
        try:
            worker.start()
        except RuntimeError:
            self.slots.release()
            raise

    def _serve(self, request, address):
        try:
            self.finish_request(request, address)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except Exception:
            self.handle_error(request, address)
        finally:
            try:
                self.shutdown_request(request)
            finally:
                self.slots.release()
