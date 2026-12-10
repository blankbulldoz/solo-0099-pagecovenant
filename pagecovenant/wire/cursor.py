from ..faults import Refusal


class Cursor:
    def __init__(self, raw):
        self.raw = memoryview(raw)
        self.at = 0

    def take(self, size):
        end = self.at + size
        if end > len(self.raw):
            raise Refusal("truncated", "原件在字段结束前截断。", offset=len(self.raw))
        result = self.raw[self.at:end]
        self.at = end
        return result

    def unpack(self, layout):
        return layout.unpack(self.take(layout.size))

    def finish(self):
        if self.at != len(self.raw):
            raise Refusal("trailing", "封尾之后仍有字节。", offset=self.at)
