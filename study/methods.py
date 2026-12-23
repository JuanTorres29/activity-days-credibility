"""The pieces of the study: what was expected of a day, short recordings, the weight they deserve, and the score."""
import numpy as np
import pandas as pd

FOLDS = 10


def expected(days, value, hours=True):
    """What is expected that day for the person's age and sex, the day of the week and the hours the sensor was worn."""
    a, m = (days["age"].to_numpy(float) - 65) / 10, days["male"].to_numpy(float)
    worn = days["worn"].to_numpy(float) / days["worn"].mean() - 1
    week = pd.get_dummies(days["weekday"]).to_numpy(float)[:, 1:]
    X = np.column_stack([np.ones(len(days)), a, a**2, m, m * a, m * a**2, week] + ([worn, worn**2] if hours else []))
    return X @ np.linalg.lstsq(X, value, rcond=None)[0]


def windows(days, size):
    """Every run of `size` valid days of each person: whose it is, its average, and a weight that adds up to one per person.

    `days` has one row per person and one column per day, with NaN where the day is not valid.
    """
    who, average = [], []
    for i, row in enumerate(days):
        v = row[~np.isnan(row)]
        if len(v) >= size:
            total = np.concatenate([[0], np.cumsum(v)])
            average.append((total[size:] - total[:-size]) / size)
            who.append(np.full(len(v) - size + 1, i))
    who, average = np.concatenate(who), np.concatenate(average)
    return who, average, 1 / np.bincount(who, minlength=len(days))[who]


def weight(short, whole, w, like):
    """The share of a short recording's distance from the usual that the whole recording confirms, and what is usual in each one for people with the same `like`."""
    root = np.sqrt(w)[:, None]
    usual = np.linalg.lstsq(like * root, np.column_stack([short, whole]) * root, rcond=None)[0]
    short, whole = (np.column_stack([short, whole]) - like @ usual).T
    return (w * short * whole).sum() / (w * short**2).sum(), usual[:, 0], usual[:, 1]


def lasting(days, w=None, gap=3):
    """How much of the differences between people lasts: the covariance of days at least `gap` days apart."""
    w = np.ones(len(days)) if w is None else w
    top = bottom = 0
    for i in range(days.shape[1]):
        for j in range(i + gap, days.shape[1]):
            both = days[:, i] * days[:, j]
            ok = ~np.isnan(both)
            top, bottom = top + (w * both)[ok].sum(), bottom + w[ok].sum()
    return top / bottom


def logistic(X, y, w):
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        step = np.linalg.solve((X * (w * p * (1 - p))[:, None]).T @ X + 1e-6 * w.mean() * np.eye(len(b)), X.T @ (w * (y - p)))
        b += step
        if np.abs(step).max() < 1e-7:
            break
    return b


def surprise(score, y):
    """Deviance of each person: how surprising what happened is, given the odds the model gave."""
    score = np.clip(score, -30, 30)
    return 2 * (np.log1p(np.exp(score)) - y * score)


def folds(place, turn):
    """Ten parts to learn from nine and predict the other. People of the same sampling area always go together."""
    areas = place.max() + 1
    return (np.random.default_rng(turn).permutation(areas) % FOLDS)[place]


def concordance(score, y, w):
    """The chance that someone who died had a higher score than someone who did not."""
    order = np.argsort(score, kind="stable")
    score, dead, alive = score[order], (w * y)[order], (w * (1 - y))[order]
    _, group = np.unique(score, return_inverse=True)
    dead, alive = np.bincount(group, dead), np.bincount(group, alive)
    return (dead * (np.cumsum(alive) - alive / 2)).sum() / (dead.sum() * alive.sum())
