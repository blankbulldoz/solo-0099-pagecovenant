from dataclasses import dataclass
from enum import IntEnum

from ..limits import PAGE_BYTES


class Action(IntEnum):
    WRITE = 1
    ZERO = 2
    WITHDRAW = 3


@dataclass(frozen=True, slots=True)
class Claim:
    page: int
    generation: int
    action: Action
    payload: bytes = b""

    def content(self):
        if self.action == Action.WITHDRAW:
            return None
        if self.action == Action.ZERO:
            return bytes(PAGE_BYTES)
        return self.payload


@dataclass(frozen=True, slots=True)
class Mark:
    offset: int
    wire_bytes: int
    encoding: int


@dataclass(frozen=True, slots=True)
class Witness:
    medium: str
    lane: str
    pages: int
    claims: tuple[Claim, ...]


@dataclass(frozen=True, slots=True)
class Received:
    witness: Witness
    version: int
    identity: str
    semantic: str
    marks: tuple[Mark, ...]
    wire_bytes: int
