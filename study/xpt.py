"""A small reader for SAS transport files: whole tables, or a few columns of a very long one in pieces."""
import pathlib
import struct

import numpy as np
import pandas as pd

CARD, HEAD = 80, 200_000


def layout(head):
    """The columns of a file, how wide a row is and where the first one starts."""
    at = head.index(b"HEADER RECORD*******NAMESTR HEADER RECORD!!!!!!!")
    count = int(head[at + 54:at + 58])
    start, size = at + CARD, 140
    columns = {}
    for i in range(count):
        r = head[start + i * size:start + (i + 1) * size]
        kind, _, length, _ = struct.unpack(">hhhh", r[:8])
        columns[r[8:16].decode("ascii").strip()] = kind, struct.unpack(">l", r[84:88])[0], length
    end = start + -(-count * size // CARD) * CARD
    assert head[end:end + 20] == b"HEADER RECORD*******"
    return columns, sum(length for _, _, length in columns.values()), end + CARD


def decode(rows, column):
    """One column of some rows of bytes."""
    kind, offset, length = column
    block = np.asarray(rows[:, offset:offset + length])
    if kind == 2:
        return np.char.strip(np.ascontiguousarray(block).view(f"S{length}").ravel()).astype(str)
    eight = np.zeros((len(block), 8), np.uint8)
    eight[:, :length] = block
    x = eight.view(">u8").ravel().astype(np.uint64)
    fraction = (x & np.uint64(0x00FFFFFFFFFFFFFF)).astype(float) / 2.0 ** 56
    value = fraction * 16.0 ** (((x >> np.uint64(56)) & np.uint64(0x7F)).astype(float) - 64)
    value[(x >> np.uint64(63)) == 1] *= -1
    value[(fraction == 0) & (eight[:, 0] != 0)] = np.nan  # SAS writes a missing number as a letter or a dot
    return value


class Xpt:
    def __init__(self, path):
        path = pathlib.Path(path)
        with open(path, "rb") as f:
            self.columns, width, first = layout(f.read(HEAD))
        self.rows = (path.stat().st_size - first) // width
        self.raw = np.memmap(path, np.uint8, "r", first, (self.rows, width))
        while self.rows and (self.raw[self.rows - 1] == 32).all():  # blank padding of the last card
            self.rows -= 1

    def column(self, name, a=0, b=None):
        return decode(self.raw[a:self.rows if b is None else min(b, self.rows)], self.columns[name])

    def table(self, names=None):
        names = names or list(self.columns)
        return pd.DataFrame({n: self.column(n) for n in names})
