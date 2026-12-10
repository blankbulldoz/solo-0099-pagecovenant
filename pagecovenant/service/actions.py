from ..claims import draft, history, inspection
from ..decision import certificate, difference, materialize, window
from ..wire import codec, repack
from . import receiving
from .responses import attachment, structured


def author(request):
    witness = draft.parse(request)
    return attachment(codec.encode(witness, request.get("version", 2)), "witness.pcv")


def inspect(request):
    return structured(inspection.view(receiving.one(request.get("wire"))))


def trace(request):
    item = receiving.one(request.get("wire"))
    return structured(history.trace(item, request.get("page"), request.get("limit", 50)))


def adjudicate(request):
    decision = receiving.review(request.get("inputs"))
    start, stop = window.selection(request, decision.pages)
    return structured(window.view(decision, start, stop, limit=request.get("limit", 100),
                                  state=request.get("state")))


def extract(request):
    decision = receiving.review(request.get("inputs"))
    start, stop = window.selection(request, decision.pages)
    raw, _ = materialize.collect(decision, start, stop)
    return attachment(raw, "recovered-pages.bin")


def compare(request):
    left = receiving.review(request.get("inputs"))
    right = receiving.review(request.get("against"))
    start, stop = window.selection(request, left.pages)
    return structured(difference.compare(left, right, start, stop, request.get("limit", 50)))


def reseal(request):
    item = receiving.one(request.get("wire"))
    raw = repack.convert(item, request.get("version", 2), request.get("storage", "compact"))
    return attachment(raw, "resealed.pcv")


def issue(request):
    decision = receiving.review(request.get("inputs"))
    start, stop = window.selection(request, decision.pages)
    return structured(certificate.issue(decision, start, stop))


def verify(request):
    decision = receiving.review(request.get("inputs"))
    return structured(certificate.verify(decision, request.get("certificate")))


def receive(request):
    return structured(receiving.batch(request.get("inputs")))
