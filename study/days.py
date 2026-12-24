"""One row per person and day: how long the sensor was worn, how much the person moved and how much they sat."""
import pathlib
import tempfile
import zipfile

import numpy as np
import pandas as pd

from xpt import Xpt

RAW, OUT = pathlib.Path("data/raw"), pathlib.Path("data")
DAY, WEEK, PEOPLE = 1440, 7, 400
STILL, STILLER = 100, 22  # counts per minute on the hip: the usual line under which a person sits, and the one closest to a posture sensor (Koster, 2016)
STILL_WRIST = 10.558  # MIMS units per minute: Koster's line on the wrist (Karas, 2022)
OVER = (500, 1000, 1500, 2020, 3000)  # lines on the hip. Moderate effort starts at 2,020 (Troiano, 2008)
OVER_WRIST = (19.614, 25, 30, 35, 40, 50)  # and on the wrist, where it starts at 19.614 (Karas, 2022)


def runs(mask):
    """Where each stretch of true minutes starts and ends (the end is one past the last)."""
    edge = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)


def not_worn(counts):
    """At least 60 minutes in a row without movement, forgiving one or two minutes of up to 100 counts (Troiano, 2008).

    `counts` has one row per person, with NaN where there is no record.
    """
    flat = np.column_stack([counts, np.full(len(counts), np.nan)]).ravel()  # a wall between one person and the next
    zero, low = flat == 0, (flat > 0) & (flat <= 100)
    start, end = runs(low)
    long = end - start >= 3
    move = ~(zero | low)
    for a, b in zip(start[long], end[long]):
        move[a:b] = True
    start, end = runs(~move)
    index = np.arange(len(flat))
    after = np.minimum.accumulate(np.where(zero, index, len(flat))[::-1])[::-1]  # the next minute at zero
    before = np.maximum.accumulate(np.where(zero, index, -1))  # and the last one
    a, b = after[start], before[end - 1]
    keep = b - a + 1 >= 60
    change = np.zeros(len(flat) + 1, np.int32)
    np.add.at(change, a[keep], 1)
    np.add.at(change, b[keep] + 1, -1)
    return (np.cumsum(change)[:-1] > 0).reshape(len(counts), -1)[:, :-1]


def sat(still):
    """Minutes in stretches of 30 or more, and how many times the person went from moving to still. One row per day."""
    start, end = runs(np.column_stack([still, np.zeros(len(still), bool)]).ravel())
    row, length = start // (still.shape[1] + 1), end - start
    return np.bincount(row, length * (length >= 30), len(still)).astype(int)


def hip(path):
    """147 million minutes of counts from a sensor on the hip, taken off to sleep."""
    x = Xpt(path)
    who = x.column("SEQN").astype(np.int32)
    first = np.flatnonzero(np.concatenate([[True], who[1:] != who[:-1]]))
    last = np.concatenate([first[1:], [len(who)]])
    tables = []
    for c in range(0, len(first), PEOPLE):
        a, b = first[c:c + PEOPLE], last[c:c + PEOPLE]
        n, person = len(a), np.repeat(np.arange(len(a)), b - a)
        minute = x.column("PAXN", a[0], b[-1]).astype(int) - 1

        def grid(name):
            g = np.full((n, WEEK * DAY), np.nan)
            g[person, minute] = x.column(name, a[0], b[-1])
            return g

        counts = grid("PAXINTEN")
        worn = (~not_worn(counts) & ~np.isnan(counts)).reshape(-1, DAY)  # from here on, one row per person and day
        counts = np.nan_to_num(counts).reshape(-1, DAY)
        still = worn & (counts < STILL)
        moving = worn & ~still
        good = [x.column("PAXSTAT", i, i + 1)[0] == 1 and x.column("PAXCAL", i, i + 1)[0] == 1 for i in a]
        tables.append(pd.DataFrame({
            "seqn": np.repeat(who[a], WEEK), "day": np.tile(np.arange(WEEK), n), "weekday": np.nanmax(grid("PAXDAY").reshape(-1, DAY), axis=1, initial=0).astype(int),
            "worn": worn.sum(1), "awake": worn.sum(1), "moved": (counts * worn).sum(1), "sitting": still.sum(1), "sitting_30": sat(still), "sitting_22": (worn & (counts < STILLER)).sum(1),
            "sat_down": (moving[:, :-1] & still[:, 1:]).sum(1), "reliable": np.repeat(good, WEEK), **{f"over_{line}": (worn & (counts >= line)).sum(1) for line in OVER},
        }))
    return pd.concat(tables, ignore_index=True)


def wrist(daily, minutes):
    """A sensor on the wrist, worn day and night: the CDC's summary of each day, and its minutes for how the person sat. Movement is in MIMS units."""
    t = Xpt(daily).table(["SEQN", "PAXDAYD", "PAXDAYWD", "PAXTMD", "PAXVMD", "PAXMTSD", "PAXWWMD", "PAXSWMD", "PAXUMD"])
    days = pd.DataFrame({
        "seqn": t["SEQN"].astype(int), "day": t["PAXDAYD"].astype(int), "weekday": t["PAXDAYWD"].astype(int),
        "worn": t["PAXWWMD"] + t["PAXSWMD"] + t["PAXUMD"], "awake": t["PAXWWMD"], "asleep": t["PAXSWMD"], "moved": t["PAXMTSD"],
        "reliable": (t["PAXTMD"] == DAY) & (t["PAXVMD"] >= 1380) & (t["PAXMTSD"] > 0),  # a whole day, recorded almost without faults
    })
    m = pd.read_parquet(minutes)
    which = m["seqn"].to_numpy(np.int64) * 10 + m["day"].to_numpy()
    first = np.flatnonzero(np.concatenate([[True], which[1:] != which[:-1]]))
    first = first[np.diff(np.append(first, len(which))) == DAY]  # the first and the last day of each person are cut
    minute = (first[:, None] + np.arange(DAY)).ravel()
    awake = (m["status"].to_numpy()[minute] == 1).reshape(-1, DAY)
    moved = m["thousandths"].to_numpy()[minute].reshape(-1, DAY)
    still = awake & (moved < 1000 * STILL_WRIST)
    moving = awake & ~still
    days = days.merge(pd.DataFrame({
        "seqn": which[first] // 10, "day": which[first] % 10, "sitting": still.sum(1), "sitting_30": sat(still),
        "sat_down": (moving[:, :-1] & still[:, 1:]).sum(1), "awake_minutes": awake.sum(1), **{f"over_{line}": (awake & (moved >= 1000 * line)).sum(1) for line in OVER_WRIST},
    }), how="left", on=["seqn", "day"])
    assert (days["awake_minutes"].isna() | (days["awake_minutes"] == days["awake"])).all(), "the minutes do not add up to the CDC's own summary of the day"
    return days.drop(columns="awake_minutes")


if __name__ == "__main__":
    tables = []
    for cycle in "CD":
        with tempfile.TemporaryDirectory() as folder, zipfile.ZipFile(RAW / f"PAXRAW_{cycle}.zip") as pack:
            tables.append(hip(pack.extract(pack.namelist()[0], folder)))
    pd.concat(tables, ignore_index=True).to_parquet(OUT / "hip.parquet")
    pd.concat([wrist(RAW / f"PAXDAY_{cycle}.xpt", RAW / f"PAXMIN_{cycle}.parquet") for cycle in "GH"], ignore_index=True).to_parquet(OUT / "wrist.parquet")
    for name in ("hip", "wrist"):
        t = pd.read_parquet(OUT / f"{name}.parquet")
        print(f"{name}: {t['seqn'].nunique():,} people, {len(t):,} days")
