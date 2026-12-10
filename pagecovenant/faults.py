class Refusal(ValueError):
    def __init__(self, code, detail, *, offset=None, status=422):
        super().__init__(detail)
        self.code = code
        self.detail = detail
        self.offset = offset
        self.status = status

    def view(self):
        result = {"code": self.code, "detail": self.detail}
        if self.offset is not None:
            result["offset"] = self.offset
        return result
