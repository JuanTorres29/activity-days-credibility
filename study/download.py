"""Download the public NHANES files the study needs into data/raw. Nothing is redistributed in this repository.

Most of them add up to 1 GB. The minutes of the wrist sensor take 17 GB more: they are read on the way, and only what the study uses is written, 0.3 GB.
"""
import concurrent.futures
import pathlib
import time
import urllib.request

import numpy as np
import pandas as pd

from xpt import decode, layout, HEAD

RAW = pathlib.Path("data/raw")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research script)"}
SURVEY = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public"
MINUTES = "https://ftp.cdc.gov/pub/NHANES/LargeDataFiles"
DEATHS = "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality"
YEARS = {"C": 2003, "D": 2005, "G": 2011, "H": 2013}
ANSWERS = ["DEMO", "BMX", "SMQ", "DIQ", "HUQ", "MCQ", "PFQ"]  # who they are, weight, smoking, diabetes, own rating, diagnoses, walking
PIECE, PADDING = 500_000, 10  # minutes read at a time, and rows at the end of a file that could be blank


def files():
    for cycle, year in YEARS.items():
        folder = f"{SURVEY}/{year}/DataFiles"
        for name in ANSWERS:
            yield f"{name}_{cycle}.xpt", f"{folder}/{name}_{cycle}.xpt"
        sensor = f"PAXRAW_{cycle}.zip" if year < 2010 else f"PAXDAY_{cycle}.xpt"
        yield sensor, f"{folder}/{sensor}"
        yield f"MORT_{cycle}.dat", f"{DEATHS}/NHANES_{year}_{year + 1}_MORT_2019_PUBLIC.dat"


def insist(work, tries=5):
    for attempt in range(tries):
        try:
            return work()
        except OSError:
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))


def ask(url, headers={}):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS | headers), timeout=300)


def save(name, url):
    path, part = RAW / name, RAW / f"{name}.part"

    def work():
        with ask(url) as answer, open(part, "wb") as f:
            while block := answer.read(1 << 20):
                f.write(block)
        size = answer.headers["Content-Length"]
        if size and part.stat().st_size != int(size):
            raise OSError(f"{name} came cut short")
        part.replace(path)

    if not path.exists():
        insist(work)
    return path.stat().st_size


def between(url, a, b):
    """The bytes of a file from a to b."""
    def work():
        with ask(url, {"Range": f"bytes={a}-{b - 1}"}) as answer:
            block = answer.read()
        if len(block) != b - a:
            raise OSError(f"{url} came cut short")
        return block

    return insist(work)


def minutes(cycle, pool):
    """Every minute of the wrist sensor: whose it is, if the person was awake (1), asleep (2) or without the sensor (3), and how much they moved."""
    path, url = RAW / f"PAXMIN_{cycle}.parquet", f"{MINUTES}/PAXMIN_{cycle}.xpt"
    if path.exists():
        return
    with ask(url) as answer:
        size = int(answer.headers["Content-Length"])
    columns, width, first = layout(between(url, 0, HEAD))
    rows = (size - first) // width

    def piece(a):
        raw = np.frombuffer(between(url, first + a * width, first + min(a + PIECE, rows) * width), np.uint8).reshape(-1, width)
        raw = raw[: len(raw) - (raw[-PADDING:] == 32).all(1).sum()]
        seqn, day, status, faults, moved = (decode(raw, columns[c]).astype(float) for c in ("SEQN", "PAXDAYM", "PAXPREDM", "PAXQFM", "PAXMTSM"))
        return pd.DataFrame({"seqn": seqn.astype(np.int32), "day": day.astype(np.int8), "status": np.where(faults > 0, 0, status).astype(np.int8), "thousandths": np.round(1000 * moved).astype(np.int32)})

    pd.concat(pool.map(piece, range(0, rows, PIECE)), ignore_index=True).to_parquet(path)


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        sizes = list(pool.map(lambda item: save(*item), files()))
    print(f"{len(sizes)} files, {sum(sizes) / 1e6:.0f} MB")
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for cycle in "GH":
            minutes(cycle, pool)
            print(f"PAXMIN_{cycle}: {(RAW / f'PAXMIN_{cycle}.parquet').stat().st_size / 1e6:.0f} MB kept")
