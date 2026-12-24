"""The pieces of the study: what was expected of a day, short recordings, the weight they deserve, and the score."""
import numpy as np
import pandas as pd

FOLDS = 10


def expected(days, value, hours="awake"):
    """What is expected that day for the person's age and sex, the day of the week and the hours the person was awake with the sensor on."""
    a, m = (days["age"].to_numpy(float) - 65) / 10, days["male"].to_numpy(float)
    X = [np.ones(len(days)), a, a**2, m, m * a, m * a**2, pd.get_dummies(days["weekday"]).to_numpy(float)[:, 1:]]
    if hours:
        h = days[hours].to_numpy(float) / days[hours].mean() - 1
        X += [h, h**2]
    X = np.column_stack(X)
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


def lasting(days, w=None, gap=3, other=None):
    """How much of the differences between people lasts: the covariance of days at least `gap` days apart, of one measure or of two."""
    w, other = np.ones(len(days)) if w is None else w, days if other is None else other
    top = bottom = 0
    for i in range(days.shape[1]):
        for j in range(days.shape[1]):
            if abs(i - j) >= gap:
                both = days[:, i] * other[:, j]
                ok = ~np.isnan(both)
                top, bottom = top + (w * both)[ok].sum(), bottom + w[ok].sum()
    return top / bottom


def without_noise(slopes, whole, lasts, known, w):
    """The slopes of several measures if the recording had no noise. Their errors go together, so they are corrected at once.

    `lasts` is the part of their covariance that lasts. What else is known of a person is taken as exact.
    """
    root = np.sqrt(w)[:, None]

    def spread(like):
        x = whole - like @ np.linalg.lstsq(like * root, whole * root, rcond=None)[0]
        return (x * w[:, None]).T @ x / w.sum()

    seen, noise = spread(known), spread(np.ones((len(w), 1))) - lasts
    return np.linalg.solve(seen - noise, seen @ slopes)


def logistic(X, y, w):
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        step = np.linalg.solve((X * (w * p * (1 - p))[:, None]).T @ X + 1e-6 * w.mean() * np.eye(len(b)), X.T @ (w * (y - p)))
        b += step
        if np.abs(step).max() < 1e-7:
            break
    return b


def cox(X, months, died, w):
    """The risk of dying of each person next to that of everyone still followed that month: Cox's model, with Breslow's rule for deaths in the same month."""
    seen = w > 0
    order = np.flatnonzero(seen)[np.argsort(-months[seen], kind="stable")]
    X, months, w = X[order] - X[order].mean(0), months[order], w[order]
    dead = np.flatnonzero(died[order] > 0)
    still = (np.searchsorted(-months, -months, side="right") - 1)[dead]  # the last of the people who were followed at least as long
    share = np.bincount(still, w[dead], len(w))

    def look(b):
        score = X @ b
        at_risk = w * np.exp(score - score.max())
        everyone = np.cumsum(at_risk)
        return (w[dead] * (score[dead] - score.max() - np.log(everyone[still]))).sum(), at_risk, everyone

    b = np.zeros(X.shape[1])
    fit, at_risk, everyone = look(b)
    for _ in range(50):
        usual = np.cumsum(at_risk[:, None] * X, 0)[still] / everyone[still][:, None]
        faced = np.cumsum((share / everyone)[::-1])[::-1]
        slope = (w[dead][:, None] * (X[dead] - usual)).sum(0)
        step = np.linalg.solve((X * (at_risk * faced)[:, None]).T @ X - (usual * w[dead][:, None]).T @ usual + 1e-6 * np.eye(len(b)), slope)
        while (new := look(b + step))[0] < fit - 1e-9 and np.abs(step).max() > 1e-7:
            step = step / 2
        b, (fit, at_risk, everyone) = b + step, new
        if np.abs(step).max() < 1e-7:
            break
    return b


def curve(x):
    """The columns of a curve that is free to bend at four points and straight at both ends."""
    a, b, c, d = np.quantile(x, (0.05, 0.35, 0.65, 0.95))
    over = lambda k: np.clip(x - k, 0, None) ** 3
    bend = lambda k: (over(k) - over(d)) / (d - k)
    return np.column_stack([x, bend(a) - bend(c), bend(b) - bend(c)])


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
