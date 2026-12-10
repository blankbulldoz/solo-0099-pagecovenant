from struct import Struct

HEADER = Struct(">4sB12s12sHH")
CLAIM = Struct(">2sHIBBH")
CHECK = Struct(">I")
TRAILER = Struct(">4s32s")
MARKER = b"PCV!"
RECORD = b"Q+"
ENDING = b"PEND"
