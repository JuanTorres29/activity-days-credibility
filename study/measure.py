"""How much of what a recording of several days says about the risk of death is left in one to four of them, and what sitting says next to activity."""
import concurrent.futures
import pathlib

import numpy as np
import pandas as pd

from methods import concordance, cox, curve, expected, folds, lasting, logistic, surprise, weight, windows, without_noise, FOLDS

OUT = pathlib.Path("results")
HIP, WRIST = "Hip, 2003 to 2006", "Wrist, 2011 to 2014"
HORIZON = {HIP: 120, WRIST: 57}  # months in which everyone was followed
NINE, ALL = "Nine years", "Until the end of 2019"  # the wrist sample was followed for about nine years at most, and the hip one for 17
YEARS = {NINE: (-1, 108), "The first five": (-1, 60), "Five to ten": (60, 120), "After ten": (120, np.inf), ALL: (-1, np.inf)}  # deaths after the first month and up to the second, counted from the recording
ACTIVITY, SITTING, LONG, AGAIN, HARD, AWAKE = "Total activity", "Sitting", "Sitting 30 minutes or more", "Chance of sitting down", "Moderate to vigorous activity", "Hours awake"
LINES = {
    HIP: {HARD: "over_2020"} | {f"Minutes over {line} counts": f"over_{line}" for line in (500, 1000, 1500, 3000)},
    WRIST: {HARD: "over_19.614"} | {f"Minutes over {line} MIMS": f"over_{line}" for line in (25, 30, 35, 40, 50)},
}
UNITS = f"{ACTIVITY} without the logarithm"
AGE_SEX, AND_HEALTH, AND_HOURS = "Age and sex", "Age, sex and health", "Age, sex and hours awake"
CURVES = {f"{name}, along a curve": name for name in (ACTIVITY, UNITS)}
CUTS = {f"{ACTIVITY}, in thirds": 3, f"{ACTIVITY}, in fifths": 5, f"{ACTIVITY}, in tenths": 10}
ANY, KNOWN, UNKNOWN = "Any day", "The most active day, and the model knows it", "The most active day, taken for any other"
SIZES = (1, 2, 3, 4)  # valid days in a row
TURNS, DRAWS, FEWER = 5, 1000, 300  # ways to split the people, and samples drawn again for the intervals: main results and doubts
SICK = ["diabetes", "heart_failure", "coronary", "heart_attack", "stroke", "emphysema", "cancer", "walks_badly"]
ASKED = ["smoker", "ex_smoker", *SICK]
ANSWERS = [*ASKED, "health", "bmi", "school", "income"]


def survey(device, ages=(50, 84)):
    """Everyone of those ages who was examined and followed, and every day of their sensors."""
    hip = device == HIP
    ages = ages if hip else (ages[0], min(ages[1], 79))  # NHANES writes 80 for anyone older since 2007, and 85 before
    people = pd.read_parquet("data/people.parquet").query("months >= 0")
    people = people[people["cycle"].isin(["C", "D"] if hip else ["G", "H"]) & people["age"].between(*ages)]
    return people, pd.read_parquet(f"data/{'hip' if hip else 'wrist'}.parquet").merge(people[["seqn", "age", "male"]], on="seqn")


class Data:
    """One row per person. `days` has, for each measure, every valid day as its distance from what was expected of it."""

    def __init__(self, device=HIP, least=4, worn=None, asleep=1020, horizon=None, ages=(50, 84), only=None, weights=False, sitting="sitting", plain=False, hours="awake", known=AGE_SEX):
        hip = device == HIP
        people, d = survey(device, ages)
        d = d[d["reliable"] & (d["worn"] >= (worn or (600 if hip else 1369)))]
        d = d if hip else d[d["asleep"] < asleep]  # on the wrist, a sensor left on a table looks like someone asleep (Belcher, 2021)
        d = d[d.groupby("seqn")["seqn"].transform("size") >= least]
        over = {name: d[column] for name, column in LINES[device].items()}
        usual = {"Awake with the sensor on": d["awake"], SITTING: d["sitting"], LONG: d["sitting_30"], "Days without that": 100 * (d["sitting_30"] == 0), **over}
        usual |= {} if hip else {"Asleep": d["asleep"], "Neither awake nor asleep": d["worn"] - d["awake"] - d["asleep"]}  # the CDC could not tell, and those minutes count as use
        self.usual = {name: value.mean() for name, value in usual.items()}
        moved = d["moved"].clip(lower=1000 if hip else 1)
        values = {
            ACTIVITY: moved if plain else np.log(moved), UNITS: moved, SITTING: d[sitting], LONG: d["sitting_30"], AGAIN: d["sat_down"] / (d["awake"] - d["sitting"]).clip(lower=1),
            AWAKE: d[hours or "awake"], **{name: np.sqrt(minutes) for name, minutes in over.items()},
        }
        self.days, self.unit = {}, {}
        for name, value in values.items():
            wide = d.assign(gap=value - expected(d, value.to_numpy(float), None if name == AWAKE else hours)).pivot(index="seqn", columns="day", values="gap")
            self.unit[name] = np.nanmean(wide.to_numpy(float), axis=1).std()  # one standard deviation between people
            self.days[name] = wide.to_numpy(float) / self.unit[name]
        self.people = people.set_index("seqn").loc[wide.index].reset_index()
        if only:  # some of the people, measured against everyone
            keep = only(self.people)
            self.people, self.days = self.people[keep].reset_index(drop=True), {name: days[keep] for name, days in self.days.items()}
        self.full = {name: np.nanmean(days, 1) for name, days in self.days.items()}
        self.died = dead(self.people, horizon or HORIZON[device]).to_numpy(float)
        self.ever, self.months = dead(self.people, np.inf).to_numpy(float), self.people["months"].to_numpy(float)
        self.place = self.people.groupby(["cycle", "stratum", "psu"]).ngroup().to_numpy()
        self.weight = (self.people["weight"] / self.people["weight"].mean()).to_numpy(float) if weights else np.ones(len(self.people))
        self.basic = age_and_sex(self.people)
        self.health = np.column_stack([self.basic, health(self.people)])
        self.hours = np.column_stack([self.full[AWAKE], self.full[AWAKE]**2])
        self.known = {AGE_SEX: self.basic, AND_HEALTH: self.health, AND_HOURS: np.column_stack([self.basic, self.hours])}[known]
        self.like = np.ones((len(self.people), 1)) if known == AGE_SEX else self.known


def dead(people, horizon):
    return (people["died"] == 1) & (people["months"] <= horizon)


def dead_during(data, years):
    start, stop = YEARS[years]
    return data.ever * (data.months > start) * (data.months <= stop)


def age_and_sex(people):
    a, m = (people["age"].to_numpy(float) - 65) / 10, people["male"].to_numpy(float)
    return np.column_stack([np.ones(len(people)), a, a**2, m, m * a])


def health(people):
    """Smoking, diagnoses, walking, weight, how they rate their own health, school and income."""
    bmi = people["bmi"].fillna(people["bmi"].median()).to_numpy(float)
    return np.column_stack([  # an answer that is missing counts as no, or as a middle value
        people[ASKED].fillna(0), people["health"].fillna(3) - 3, np.clip(23 - bmi, 0, None) / 5, np.clip(bmi - 30, 0, None) / 5,
        people["school"].fillna(3) - 3, people["income"].fillna(2.5) - 2.5,
    ]).astype(float)


def well(people):
    """None of seven serious diagnoses, walks without trouble and calls their own health good or better."""
    return (people[SICK].fillna(0).sum(axis=1) == 0) & (people["health"] <= 3)


def answered(people):
    return people[ANSWERS].notna().all(axis=1)


def held(data, given):
    """The columns that hold a measure equal: the measure itself, a curve of it, or groups of it with as many people each."""
    if given in CURVES:
        return curve(data.full[CURVES[given]])
    if given not in CUTS:
        return data.full[given]
    x, n = data.full[ACTIVITY], CUTS[given]
    return (np.digitize(x, np.quantile(x, np.arange(1, n) / n))[:, None] == np.arange(1, n)).astype(float)


def splits(data, turns):
    """People to learn from and people to predict, never in the same sampling area."""
    for turn in range(turns):
        fold = folds(data.place, turn)
        for f in range(FOLDS):
            yield fold != f, fold == f


def straight(x):
    return x[:, None]


def bent(x):
    """The risk may change faster among the least active half and slower among the most."""
    return np.column_stack([x, np.clip(x + 0.5, None, 0), np.clip(x - 0.5, 0, None)])


def learn(data, name, w, turns, parts, shape=straight, taken_for={}):
    """Learn from whole recordings, and score other people with a few of their days, as is or weighted.

    `parts` has each kind of short recording: whose each one is, its average, and its share of the person. `taken_for` weights one kind as if it were another.
    """
    full, died, k = shape(data.full[name]), data.died, data.known.shape[1]
    for train, test in splits(data, turns):
        b0, b = (logistic(X[train], died[train], w[train]) for X in (data.known, np.column_stack([data.known, full])))
        start, says = data.known @ b[:k], full @ b[k:]
        day, line, short = {}, {}, {}
        for kind, (who, average, share) in parts.items():
            day[kind], mine = shape(average) @ b[k:], train[who]
            line[kind] = weight(day[kind][mine], says[who][mine], (share * w[who])[mine], data.like[who][mine])
        for kind, (who, _, _) in parts.items():
            z, usual_day, usual = line[taken_for.get(kind, kind)]
            short[kind] = z, {"as_is": start[who] + day[kind], "weighted": start[who] + data.like[who] @ usual + z * (day[kind] - data.like[who] @ usual_day)}
        yield test, data.known @ b0, start + says, short


def left(data, name, w, turns, parts, shape=straight, taken_for={}):
    """What is left of a whole recording in shorter ones: 0 is having no recording, and 100 is having it all."""
    died = data.died
    t = pd.DataFrame(0.0, index=pd.Index([*parts, "all"], name="days"), columns=["weight", "as_is", "weighted"])
    nothing = whole = 0
    for test, before, after, short in learn(data, name, w, turns, parts, shape, taken_for):
        nothing, whole = nothing + (w * surprise(before, died))[test].sum(), whole + (w * surprise(after, died))[test].sum()
        for kind, (z, scores) in short.items():
            who, _, share = parts[kind]
            t.loc[kind, "weight"] += z / FOLDS / turns
            for way, score in scores.items():
                t.loc[kind, way] += (share * w[who] * surprise(score, died[who]))[test[who]].sum()
    t[["as_is", "weighted"]] = 100 * (nothing - t[["as_is", "weighted"]]) / (nothing - whole)
    t.loc["all"] = 1, 100, 100
    spread = [np.average(average**2, weights=share * w[who]) for who, average, share in parts.values()] + [np.average(data.full[name]**2, weights=w)]
    t["lasts"] = lasting(data.days[name], w) / np.array(spread)  # the same weight, against what is still there three days later or more
    return t


def tenths(data, name, w, turns):
    """Single days, from the least of the measure to the most: how many of those people died, and how many the model expected."""
    who, average, share = windows(data.days[name], 1)
    v = share * w[who]
    t = pd.DataFrame({"died": 100 * data.died[who], "as_is": 0.0, "weighted": 0.0})
    for test, _, _, short in learn(data, name, w, turns, {1: (who, average, share)}):
        for way, score in short[1][1].items():
            t.loc[test[who], way] += 100 / (1 + np.exp(-score[test[who]])) / turns
    order = np.argsort(average, kind="stable")
    group = np.empty(len(who), int)
    group[order] = np.minimum(10 * np.cumsum(v[order]) / v.sum(), 9.999).astype(int) + 1
    return t.mul(v, axis=0).groupby(group).sum().div(np.bincount(group, v)[1:], axis=0).rename_axis("tenth")


def adds(data, name, w, turns, before):
    """What a measure takes off the surprise of people the model had not seen, on top of what was already known."""
    scores = np.zeros((2, len(data.died)))
    gain = 0
    for train, test in splits(data, turns):
        for i, X in enumerate((before, np.column_stack([before, data.full[name]]))):
            s = X[test] @ logistic(X[train], data.died[train], w[train])
            scores[i, test] += s / turns
            gain += (1 - 2 * i) * (w[test] * surprise(s, data.died[test])).sum() / turns
    return pd.DataFrame([{"gain": gain, "concordance_before": concordance(scores[0], data.died, w), "concordance_after": concordance(scores[1], data.died, w)}])


def risk(data, name, w, turns, before, years=tuple(YEARS)):
    """How many times higher the death rate is with 30 more minutes of sitting a day, or one standard deviation more of another measure, and the rest equal, by the years since the recording."""
    more = 30 / data.unit[name] if name == SITTING else 1
    X, died = np.column_stack([before[:, 1:], data.full[name]]), {y: dead_during(data, y) for y in years}
    return pd.DataFrame({"risk": {y: np.exp(more * cox(X, data.months, d, w)[-1]) for y, d in died.items() if d.any()}}).rename_axis("years")


def cleaned(data, given, w, turns, known):
    """How many times higher the death rate is with 30 more minutes of sitting a day and another measure held equal, as recorded and without the noise of the recording, which the two share."""
    pair = given, SITTING
    whole, more = np.column_stack([data.full[name] for name in pair]), 30 / data.unit[SITTING]
    lasts = np.array([[lasting(data.days[a], w, other=data.days[b]) for b in pair] for a in pair])
    slopes = cox(np.column_stack([known[:, 1:], whole]), data.months, dead_during(data, NINE), w)[-2:]
    clean = without_noise(slopes, whole, lasts, known, w)
    return pd.DataFrame([{"risk": np.exp(more * slopes[1]), "without_noise": np.exp(more * clean[1]), "correlation": lasts[0, 1] / np.sqrt(lasts[0, 0] * lasts[1, 1])}])


def fifths(data, name, w, turns, before):
    """People from the least of the measure to the most: how many died for each death that a model without the measure expected of them."""
    expects = np.zeros(len(data.died))
    for train, test in splits(data, turns):
        expects[test] += 1 / (1 + np.exp(-before[test] @ logistic(before[train], data.died[train], w[train]))) / turns
    order = np.argsort(data.full[name], kind="stable")
    group = np.empty(len(order), int)
    group[order] = np.minimum(5 * np.cumsum(w[order]) / w.sum(), 4.999).astype(int) + 1
    return pd.DataFrame({"ratio": np.bincount(group, w * data.died)[1:] / np.bincount(group, w * expects)[1:]}, index=pd.RangeIndex(1, 6, name="fifth"))


def with_intervals(data, measure, draws, seed=7):
    """The result, and the 2.5 and 97.5 percentiles after drawing whole sampling areas again and learning everything from them."""
    result = measure(data.weight, TURNS)
    rng, areas = np.random.default_rng(seed), data.place.max() + 1
    times = [np.bincount(rng.integers(0, areas, areas), minlength=areas)[data.place] for _ in range(draws)]
    low, high = np.percentile([measure(data.weight * k, 1).to_numpy(float) for k in times], [2.5, 97.5], axis=0)
    for j, column in enumerate(list(result)):
        result[f"{column}_low"], result[f"{column}_high"] = low[:, j], high[:, j]
    return result.reset_index(drop=result.index.name is None)


def usual_day():
    """The average valid day in each sensor, in minutes, and the percentage of days without half an hour in a row of sitting."""
    return pd.DataFrame([{"device": device, "what": name, "average": value} for device in HORIZON for name, value in Data(device).usual.items()])


def who_is_in():
    """The people examined at those ages: the ones in the study, the ones without enough valid days, and the ones without a sensor."""
    rows = []
    for device, horizon in HORIZON.items():
        people, days = survey(device)
        inside, sensor = people["seqn"].isin(Data(device).people["seqn"]), people["seqn"].isin(days["seqn"])
        for group, who in (("In the study", inside), ("With a sensor, but fewer than four valid days", sensor & ~inside), ("Without the data of a sensor", ~sensor)):
            rows.append({"device": device, "group": group, "people": who.sum(), "deaths": dead(people, horizon)[who].sum(), "died": 100 * dead(people, horizon)[who].mean(), "without_an_answer": 100 * (~answered(people[who])).mean()})
    return pd.DataFrame(rows)


FIVE, UNTIL, HEALTHY, REST, STILLER, BENT, PLAIN, NO_HOURS, ALL_HOURS, HOURS_KNOWN, HEALTH_KNOWN = (
    "Deaths in five years", "Deaths until the end of 2019", "People in good health", "The rest of the people", "Sitting under 22 counts a minute", "A risk that bends", "Activity without the logarithm",
    "Without correcting for the hours of use", "Corrected for the hours of use, asleep or awake", "With the hours awake already in the model", "With the health questions already in the model",
)
DOUBTS = {
    HIP: {
        FIVE: {"horizon": 60}, UNTIL: {"horizon": 10**4}, "Without the deaths of the first two years": {"only": lambda p: ~dead(p, 24)},
        "Days with 8 hours or more": {"worn": 480}, "Days with 12 hours or more": {"worn": 720}, "Only people with seven valid days": {"least": 7},
        "Ages 50 to 69": {"ages": (50, 69)}, "Ages 70 to 84": {"ages": (70, 84)}, "With the survey's weights": {"weights": True}, "Only people with every health answer": {"only": answered},
        HEALTHY: {"only": well}, REST: {"only": lambda p: ~well(p)}, STILLER: {"sitting": "sitting_22"}, BENT: {}, PLAIN: {"plain": True}, NO_HOURS: {"hours": None}, HOURS_KNOWN: {"known": AND_HOURS}, HEALTH_KNOWN: {"known": AND_HEALTH},
    },
    WRIST: {
        "Without the deaths of the first two years": {"only": lambda p: ~dead(p, 24)}, "Days with 16 hours or more": {"worn": 960}, "Counting days with 17 hours asleep or more": {"asleep": 1441}, "Only people with seven valid days": {"least": 7},
        "Ages 50 to 69": {"ages": (50, 69)}, "Ages 70 to 79": {"ages": (70, 79)}, "With the survey's weights": {"weights": True}, "Only people with every health answer": {"only": answered},
        HEALTHY: {"only": well}, REST: {"only": lambda p: ~well(p)}, BENT: {}, PLAIN: {"plain": True}, NO_HOURS: {"hours": None}, ALL_HOURS: {"hours": "worn"}, HOURS_KNOWN: {"known": AND_HOURS}, HEALTH_KNOWN: {"known": AND_HEALTH},
    },
}


def job(table, device, doubt, name, given, draws):
    """One table for one measure, with something else held equal or nothing. The jobs are independent, so they run at the same time."""
    data = Data(device, **DOUBTS[device].get(doubt, {}))
    if table in ("adds", "risks", "lines", "noise", "fifths"):
        rows = []
        for known, base in ((AGE_SEX, data.basic), (AND_HEALTH, data.health)):
            before = np.column_stack([base] + [data.hours] * (table != "fifths" and name != AWAKE) + ([held(data, given)] if given and table != "noise" else []))
            if table == "noise":
                found = with_intervals(data, lambda w, turns: cleaned(data, given, w, turns, before), draws).assign(deaths=int(dead_during(data, NINE).sum()))
            elif table in ("risks", "lines"):
                years = (NINE,) if table == "lines" else (NINE, ALL) if doubt else tuple(YEARS)
                found = with_intervals(data, lambda w, turns: risk(data, name, w, turns, before, years), draws)
                found["deaths"] = [int(dead_during(data, y).sum()) for y in found["years"]]
            else:
                found = with_intervals(data, lambda w, turns: (adds if table == "adds" else fifths)(data, name, w, turns, before), draws)
            rows.append(found.assign(known=known, given=given))
        found = pd.concat(rows)
    elif table == "whole":
        found = with_intervals(data, lambda w, turns: adds(data, name, w, turns, data.basic), draws)
    elif table == "tenths":
        found = with_intervals(data, lambda w, turns: tenths(data, name, w, turns), draws)
    elif table == "chosen":
        best = np.arange(len(data.died)), np.nanmax(data.days[name], 1), np.ones(len(data.died))
        parts = {ANY: windows(data.days[name], 1), KNOWN: best, UNKNOWN: best}
        found = with_intervals(data, lambda w, turns: left(data, name, w, turns, parts, taken_for={UNKNOWN: ANY}).drop(index="all", columns="lasts"), draws)
    else:
        parts = {size: windows(data.days[name], size) for size in ((1,) if doubt else SIZES)}
        found = with_intervals(data, lambda w, turns: left(data, name, w, turns, parts, bent if doubt == BENT else straight), draws)
    return table, found.assign(device=device, people=len(data.died), measure=name, **({} if "deaths" in found else {"deaths": int(data.died.sum())}), **({"doubt": doubt} if doubt else {}))


def jobs():
    for device in HORIZON:
        for name in (ACTIVITY, SITTING, LONG, AGAIN):
            if (device, name) == (WRIST, LONG):  # a wrist is almost never still for half an hour: nine days in ten have no such stretch
                continue
            yield "left", device, "", name, "", DRAWS
            yield "whole", device, "", name, "", DRAWS
            for given in ("",) if name == ACTIVITY else ("", ACTIVITY):
                yield "adds", device, "", name, given, DRAWS
        for name in (ACTIVITY, SITTING, AWAKE):
            equal = ("", HARD, *CURVES, *CUTS) if name == SITTING else ("",)
            for given in equal:
                yield "risks", device, "", name, given, DRAWS
            if name == AWAKE:
                continue
            yield "fifths", device, "", name, "", FEWER
            yield "tenths", device, "", name, "", FEWER
            for doubt in DOUBTS[device]:
                if (doubt, name) in ((STILLER, ACTIVITY), (PLAIN, SITTING)):
                    continue
                if doubt not in (HEALTHY, REST):
                    yield "left", device, doubt, name, "", FEWER
                if doubt in (BENT, PLAIN, NO_HOURS, HOURS_KNOWN, HEALTH_KNOWN):
                    continue
                for given in ("",) if name == ACTIVITY else ("", ACTIVITY):
                    yield "adds", device, doubt, name, given, FEWER
                for given in equal if doubt not in (FIVE, UNTIL) else ():
                    yield "risks", device, doubt, name, given, FEWER
        for line in LINES[device]:
            yield "lines", device, "", SITTING, line, DRAWS
        for given in (ACTIVITY, *LINES[device]):
            yield "noise", device, "", SITTING, given, FEWER
        yield "chosen", device, "", ACTIVITY, "", FEWER


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 300)
    tables = {"people": [who_is_in()], "day": [usual_day()]}
    with concurrent.futures.ProcessPoolExecutor() as pool:
        for table, found in pool.map(job, *zip(*jobs())):
            tables.setdefault(table if "doubt" not in found else f"doubts_{table}", []).append(found)
    for name, found in tables.items():
        t = pd.concat(found, ignore_index=True)
        first = [c for c in ("device", "doubt", "people", "deaths", "measure", "known", "given", "years") if c in t and name not in ("people", "day")]
        t = t[first + [c for c in t if c not in first]]
        t.to_csv(OUT / f"{name}.csv", index=False, float_format="%.4f")
        print(f"\n{name}\n{t.round(3).to_string(index=False)}")
