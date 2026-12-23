"""A small reader for SAS transport files: whole tables, or a few columns of a very long one in pieces."""
import pathlib
import struct

import numpy as np
import pandas as pd

CARD = 80


class Xpt:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        with open(self.path, "rb") as f:
            head = f.read(200_000)
        at = head.index(b"HEADER RECORD*******NAMESTR HEADER RECORD!!!!!!!")
        count = int(head[at + 54:at + 58])
        start, size = at + CARD, 140
        self.columns = {}
        for i in range(count):
            r = head[start + i * size:start + (i + 1) * size]
            kind, _, length, _ = struct.unpack(">hhhh", r[:8])
            offset = struct.unpack(">l", r[84:88])[0]
            self.columns[r[8:16].decode("ascii").strip()] = (kind, offset, length)
        self.width = sum(length for _, _, length in self.columns.values())
        end = start + -(-count * size // CARD) * CARD
        assert head[end:end + 20] == b"HEADER RECORD*******", self.path
        self.first = end + CARD
        self.rows = (self.path.stat().st_size - self.first) // self.width
        self.raw = np.memmap(self.path, np.uint8, "r", self.first, (self.rows, self.width))
        while self.rows and (self.raw[self.rows - 1] == 32).all():  # blank padding of the last card
            self.rows -= 1

    def column(self, name, a=0, b=None):
        kind, offset, length = self.columns[name]
        block = np.asarray(self.raw[a:self.rows if b is None else min(b, self.rows), offset:offset + length])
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

    def table(self, names=None):
        names = names or list(self.columns)
        return pd.DataFrame({n: self.column(n) for n in names})
