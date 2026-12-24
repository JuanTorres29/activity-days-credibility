"""The methods on made-up people, where the answer is known, and the file reader against pandas."""
import pathlib
import sys
import types

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "study"))
import measure as study  # noqa: E402
import methods as m  # noqa: E402
from days import not_worn, runs, sat  # noqa: E402
from xpt import Xpt  # noqa: E402

RAW = pathlib.Path("data/raw")


def people(noise, slope=-0.8, count=6000, days=7, seed=3):
    """Everyone has a usual level, and each day falls around it. The risk of dying follows the average of the recording."""
    rng = np.random.default_rng(seed)
    recorded = rng.normal(size=(count, 1)) + noise * rng.normal(size=(count, days))
    recorded[rng.random(recorded.shape) < 0.1] = np.nan  # a day that is not valid, now and then
    full = np.nanmean(recorded, 1)
    basic = np.column_stack([np.ones(count), rng.normal(size=count)])
    died = (rng.random(count) < 1 / (1 + np.exp(1.2 - 0.5 * basic[:, 1] - slope * full))).astype(float)
    months = rng.exponential(300 * np.exp(-0.5 * basic[:, 1] - slope * full))
    return types.SimpleNamespace(
        days={"level": recorded}, full={"level": full}, died=died, ever=(months < 150).astype(float), months=np.ceil(np.minimum(months, 150)),
        basic=basic, known=basic, like=np.ones((count, 1)), place=rng.integers(0, 60, count), weight=np.ones(count),
    )


def test_a_stretch_starts_and_ends_where_it_should():
    start, end = runs(np.array([1, 1, 0, 0, 1, 0, 1, 1, 1], bool))
    assert start.tolist() == [0, 4, 6] and end.tolist() == [2, 5, 9]


def test_an_hour_without_movement_is_a_sensor_that_is_not_worn():
    minutes = np.full((4, 300), 500.0)
    minutes[0, 100:170] = 0  # 70 minutes at zero
    minutes[1, 100:150] = 0  # 50 minutes at zero: the person is just very still
    minutes[2, 100:170], minutes[2, 130:132] = 0, 40  # two minutes of small movements are forgiven
    minutes[3, 100:170], minutes[3, 130:133] = 0, 40  # three are not
    away = not_worn(minutes)
    assert away.sum(1).tolist() == [70, 0, 70, 0]
    assert away[0, 100:170].all() and away[2, 100:170].all()


def test_only_long_stretches_count_as_long():
    still = np.zeros((2, 200), bool)
    still[0, 10:39] = still[0, 50:80] = still[0, 190:] = True  # 29, 30 and 10 minutes
    still[1, :60] = True  # and the day after does not join the one before
    assert sat(still).tolist() == [30, 60]


def test_what_was_expected_takes_out_age_sex_weekday_and_hours():
    rng = np.random.default_rng(1)
    days = pd.DataFrame({"age": rng.uniform(50, 84, 5000), "male": rng.integers(0, 2, 5000), "awake": rng.uniform(600, 1100, 5000), "weekday": rng.integers(1, 8, 5000)})
    own = rng.normal(size=5000)
    value = own - 0.05 * days["age"] + 0.4 * days["male"] + 0.002 * days["awake"] + 0.3 * (days["weekday"] == 1)
    assert np.corrcoef(value - m.expected(days, value.to_numpy()), own)[0, 1] > 0.995


def test_windows_skip_the_days_that_are_not_valid():
    who, average, share = m.windows(np.array([[1, 2, np.nan, 6], [np.nan, 3, np.nan, np.nan]]), 2)
    assert who.tolist() == [0, 0] and average.tolist() == [1.5, 4] and share.tolist() == [0.5, 0.5]


@pytest.mark.parametrize("noise", [0.5, 1, 1.5])
def test_the_weight_is_the_one_of_credibility(noise):
    data = people(noise, count=20000)
    who, average, share = m.windows(data.days["level"], 1)
    counted = np.sum(~np.isnan(data.days["level"]), 1)
    expected = (1 + noise**2 * np.mean(1 / counted)) / (1 + noise**2)  # n / (n + K), against a recording that has noise too
    assert m.weight(average, data.full["level"][who], share, data.like[who])[0] == pytest.approx(expected, abs=0.02)
    assert m.lasting(data.days["level"]) == pytest.approx(1, abs=0.04)


def test_a_day_weighs_less_when_the_model_already_knew_part_of_what_it_says():
    rng = np.random.default_rng(8)
    asked = rng.normal(size=60000)  # say, how the person walks
    level = 2 + 0.8 * asked + 0.6 * rng.normal(size=60000)
    day = level + rng.normal(size=60000)
    alone, asked_first = (m.weight(day, level, np.ones(60000), like) for like in (np.ones((60000, 1)), np.column_stack([np.ones(60000), asked])))
    assert alone[0] == pytest.approx(1 / 2, abs=0.02)  # 0.64 + 0.36 against one more of noise
    assert asked_first[0] == pytest.approx(0.36 / 1.36, abs=0.02)
    assert asked_first[2] == pytest.approx([2, 0.8], abs=0.02)


def test_what_lasts_is_not_fooled_by_days_that_look_like_the_day_before():
    rng = np.random.default_rng(5)
    shock = rng.normal(size=(40000, 8))
    days = rng.normal(size=(40000, 1)) + shock[:, 1:] + shock[:, :-1]  # a good day helps the next one too
    assert np.cov(days[:, 0], days[:, 1])[0, 1] > 1.9
    assert m.lasting(days) == pytest.approx(1, abs=0.04)


def test_the_odds_come_back_and_a_weight_of_two_is_the_same_person_twice():
    data = people(0, count=30000)
    X = np.column_stack([data.basic, data.full["level"]])
    assert m.logistic(X, data.died, data.weight) == pytest.approx([-1.2, 0.5, -0.8], abs=0.06)
    twice = np.arange(500)
    w = np.ones(3000)
    w[twice] = 2
    again = np.concatenate([np.arange(3000), twice])
    assert m.logistic(X[:3000], data.died[:3000], w) == pytest.approx(m.logistic(X[again], data.died[again], np.ones(3500)), abs=1e-5)


def test_the_risk_comes_back_and_no_other_answer_fits_better():
    data = people(0, count=5000)
    X = np.column_stack([data.basic[:, 1], data.full["level"]])
    b = m.cox(X, data.months, data.ever, data.weight)
    assert b == pytest.approx([0.5, -0.8], abs=0.06)

    def fit(b):  # one death at a time, against everyone still followed that month
        risk = np.exp(X @ b)
        return sum(np.log(risk[i] / risk[data.months >= data.months[i]].sum()) for i in np.flatnonzero(data.ever))

    assert all(fit(b) > fit(b + step) for step in ([0.01, 0], [-0.01, 0], [0, 0.01], [0, -0.01]))


def test_a_weight_of_two_is_the_same_person_twice_for_the_risk_too():
    data = people(0, count=1500)
    X = np.column_stack([data.basic[:, 1], data.full["level"]])
    w = np.where(np.arange(1500) < 300, 2.0, 1.0)
    again = np.concatenate([np.arange(1500), np.arange(300)])
    assert m.cox(X, data.months, data.ever, w) == pytest.approx(m.cox(X[again], data.months[again], data.ever[again], np.ones(1800)), abs=1e-5)
    nobody = np.where(np.arange(1500) < 300, 0.0, 1.0)  # and a weight of zero, nobody
    assert m.cox(X, data.months, data.ever, nobody) == pytest.approx(m.cox(X[300:], data.months[300:], data.ever[300:], np.ones(1200)), abs=1e-5)


def test_the_curve_bends_in_the_middle_and_is_straight_at_the_ends():
    x = np.linspace(-3, 3, 601)
    bend = np.abs(np.diff(m.curve(x), 2, axis=0)).max(1)
    assert bend[:28].max() < 1e-9 and bend[-28:].max() < 1e-9 and bend[100:500].min() > 1e-6
    smooth = np.column_stack([np.ones(601), m.curve(x)])
    for shape in (x, np.tanh(x), 1 / (1 + np.exp(-2 * x))):
        assert np.abs(smooth @ np.linalg.lstsq(smooth, shape, rcond=None)[0] - shape).max() < 0.12


def test_the_concordance_counts_pairs():
    assert m.concordance(np.array([1, 2, 2, 3.0]), np.array([0, 0, 1, 1.0]), np.ones(4)) == pytest.approx(3.5 / 4)


def test_people_of_the_same_area_go_together():
    place = np.random.default_rng(2).integers(0, 40, 2000)
    fold = m.folds(place, 0)
    assert all(len(set(fold[place == p])) == 1 for p in range(40)) and len(set(fold)) == m.FOLDS


@pytest.mark.parametrize("noise", [0.6, 1, 1.5])
def test_what_is_left_follows_the_rule(noise):
    """A day that the recording confirms in a share Z keeps Z when it is weighted, and 2 - 1/Z as is."""
    data = people(noise, slope=-0.5, count=40000)
    t = study.left(data, "level", data.weight, 1, {1: m.windows(data.days["level"], 1)})
    z = t.loc[1, "weight"]
    assert t.loc[1, "weighted"] == pytest.approx(100 * z, abs=3)
    assert t.loc[1, "as_is"] == pytest.approx(100 * (2 - 1 / z), abs=5)


def test_the_best_day_only_helps_who_knows_it_is_the_best():
    data = people(1, slope=-0.5, count=40000)
    best = np.arange(40000), np.nanmax(data.days["level"], 1), np.ones(40000)
    t = study.left(data, "level", data.weight, 1, {"any": m.windows(data.days["level"], 1), "known": best, "unknown": best}, taken_for={"unknown": "any"})["weighted"]
    assert t["unknown"] < t["any"] - 10 and t["known"] > t["any"] + 5


def test_a_real_signal_adds_and_an_empty_one_does_not():
    data = people(0.5)
    data.full["empty"] = np.random.default_rng(9).normal(size=len(data.died))
    assert study.adds(data, "level", data.weight, 1, data.basic).loc[0, "gain"] > 300
    assert study.adds(data, "empty", data.weight, 1, data.basic).loc[0, "gain"] < 4


def risk(data, name, before, years=study.ALL):
    return study.risk(data, name, data.weight, 1, before, (years,)).loc[years, "risk"]


def test_the_risk_of_one_measure_with_the_other_held_equal():
    data = people(0, count=30000)
    data.full["shadow"] = data.full["level"] + np.random.default_rng(4).normal(size=30000)  # it only knows what the level knows, and worse
    assert risk(data, "shadow", data.basic) < 0.75
    assert risk(data, "shadow", np.column_stack([data.basic, data.full["level"]])) == pytest.approx(1, abs=0.04)


def test_a_risk_that_wears_off_is_seen_by_the_years_since_the_recording():
    data = people(0, count=60000)
    rng = np.random.default_rng(11)
    early, late = rng.exponential(200 * np.exp(0.8 * data.full["level"])), 60 + rng.exponential(200, 60000)  # after five years, the level says nothing
    data.months = np.ceil(np.where(early <= 60, early, late))
    data.ever = (data.months <= 200).astype(float)
    assert risk(data, "level", data.basic, "The first five") == pytest.approx(np.exp(-0.8), abs=0.03)
    assert risk(data, "level", data.basic, "After ten") == pytest.approx(1, abs=0.04)
    assert np.exp(-0.8) + 0.1 < risk(data, "level", data.basic) < 0.9  # one number for all the years hides both
    assert sum(study.dead_during(data, years).sum() for years in ("The first five", "Five to ten", "After ten")) == data.ever.sum()


def test_wide_groups_leave_part_of_the_measure_unequal():
    data = people(0, count=30000)
    data.full[study.ACTIVITY] = data.full["level"]
    data.full["shadow"] = data.full["level"] + 0.5 * np.random.default_rng(4).normal(size=30000)
    thirds, tenths, along = (risk(data, "shadow", np.column_stack([data.basic, study.held(data, given)])) for given in (*list(study.CUTS)[::2], list(study.CURVES)[0]))
    assert study.held(data, list(study.CUTS)[0]).sum(0) == pytest.approx([10000, 10000], abs=1)
    assert thirds < tenths - 0.05 < along - 0.05 and along == pytest.approx(1, abs=0.05)


def test_a_curve_holds_equal_what_a_straight_line_does_not():
    data = people(0, count=30000)
    data.full[study.ACTIVITY] = np.exp(data.full["level"])  # the risk is not a straight line of what was measured
    data.full["shadow"] = data.full["level"] + 0.5 * np.random.default_rng(4).normal(size=30000)
    line, along = (risk(data, "shadow", np.column_stack([data.basic, study.held(data, given)])) for given in (study.ACTIVITY, list(study.CURVES)[0]))
    assert line < 0.85 and along == pytest.approx(1, abs=0.07)


def test_the_noise_that_two_measures_share_comes_out_of_both():
    rng = np.random.default_rng(12)
    usual = rng.multivariate_normal([0, 0], [[1, -0.7], [-0.7, 1]], 60000)
    each = usual[:, None] + rng.multivariate_normal([0, 0], [[4, -0.5], [-0.5, 1]], (60000, 5))  # activity changes more from day to day
    asked = 0.6 * usual[:, 0] + rng.normal(size=60000)
    months = rng.exponential(400 * np.exp(0.6 * usual[:, 0] - 0.5 * asked))  # sitting says nothing
    names = study.ACTIVITY, study.SITTING
    data = types.SimpleNamespace(
        days={name: each[:, :, i] for i, name in enumerate(names)}, full={name: each[:, :, i].mean(1) for i, name in enumerate(names)}, unit={study.SITTING: 30},
        months=np.ceil(months), ever=(months <= 108).astype(float),
    )
    found = study.cleaned(data, study.ACTIVITY, np.ones(60000), 1, np.column_stack([np.ones(60000), asked])).loc[0]
    assert found["risk"] > 1.1  # but it looks as if it did, because it knows part of the activity that was not measured well
    assert found["without_noise"] == pytest.approx(1, abs=0.04)
    assert found["correlation"] == pytest.approx(-0.7, abs=0.02)


def test_deaths_over_expected_are_even_when_the_measure_says_nothing():
    data = people(0.5, count=20000)
    data.full["empty"] = np.random.default_rng(6).normal(size=20000)
    assert study.fifths(data, "empty", data.weight, 1, data.basic)["ratio"].to_numpy() == pytest.approx(np.ones(5), abs=0.09)
    ratio = study.fifths(data, "level", data.weight, 1, data.basic)["ratio"].to_numpy()  # here less of it kills
    assert ratio[0] > 1.6 and ratio[4] < 0.6 and (np.diff(ratio) < 0).all()


@pytest.mark.skipif(not (RAW / "DEMO_C.xpt").exists(), reason="run study/download.py first")
@pytest.mark.parametrize("name", ["DEMO_C", "MCQ_D", "PFQ_G", "HUQ_H"])
def test_the_reader_agrees_with_pandas(name):
    mine, theirs = Xpt(RAW / f"{name}.xpt"), pd.read_sas(RAW / f"{name}.xpt", format="xport")
    assert list(mine.columns) == list(theirs) and mine.rows == len(theirs)
    for column in theirs.select_dtypes("number"):
        a, b = mine.column(column), theirs[column].to_numpy(float)
        assert np.array_equal(np.isnan(a), np.isnan(b)), column
        assert np.allclose(a, b, equal_nan=True, atol=1e-9), column
