"""One row per person: age, sex, health, and whether they died before 2020."""
import pathlib

import numpy as np
import pandas as pd

from xpt import Xpt

RAW = pathlib.Path("data/raw")


def deaths(cycle):
    """The survey linked by the National Center for Health Statistics to the death certificates, up to December 31, 2019."""
    where = {"seqn": (0, 6), "eligible": (14, 15), "died": (15, 16), "months": (45, 48)}  # months since the day the sensor was given
    t = pd.read_fwf(RAW / f"MORT_{cycle}.dat", colspecs=list(where.values()), names=list(where), na_values=["."])
    return t[t["eligible"] == 1].drop(columns="eligible")


def person(cycle):
    t = None
    for name, columns in {
        "DEMO": ["RIDAGEYR", "RIAGENDR", "DMDEDUC2", "INDFMPIR", "SDMVPSU", "SDMVSTRA", "WTMEC2YR"], "BMX": ["BMXBMI"], "SMQ": ["SMQ020", "SMQ040"],
        "DIQ": ["DIQ010"], "HUQ": ["HUQ010"], "MCQ": ["MCQ160B", "MCQ160C", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ220"], "PFQ": ["PFQ061B", "PFQ061C", "PFQ054"],
    }.items():
        table = Xpt(RAW / f"{name}_{cycle}.xpt").table(["SEQN"] + columns)
        t = table if t is None else t.merge(table, on="SEQN", how="left")
    yes = lambda column: (t[column] == 1).astype(float).where(t[column].isin([1, 2]))
    hard = lambda column: t[column].isin([2, 3, 4])  # some difficulty, much difficulty, unable
    return pd.DataFrame({
        "seqn": t["SEQN"].astype(int), "cycle": cycle, "age": t["RIDAGEYR"], "male": (t["RIAGENDR"] == 1).astype(float),
        "psu": t["SDMVPSU"], "stratum": t["SDMVSTRA"], "weight": t["WTMEC2YR"],
        "school": t["DMDEDUC2"].where(t["DMDEDUC2"] <= 5), "income": t["INDFMPIR"], "bmi": t["BMXBMI"],
        "smoker": ((t["SMQ020"] == 1) & t["SMQ040"].isin([1, 2])).astype(float), "ex_smoker": ((t["SMQ020"] == 1) & (t["SMQ040"] == 3)).astype(float),
        "diabetes": yes("DIQ010"), "heart_failure": yes("MCQ160B"), "coronary": yes("MCQ160C"), "heart_attack": yes("MCQ160E"),
        "stroke": yes("MCQ160F"), "emphysema": yes("MCQ160G"), "cancer": yes("MCQ220"),
        "health": t["HUQ010"].where(t["HUQ010"] <= 5),  # how they rate it: 1 excellent, 5 poor
        "walks_badly": (hard("PFQ061B") | hard("PFQ061C") | (t["PFQ054"] == 1)).astype(float),  # a quarter of a mile, ten steps, or needs a cane or a walker
    }).merge(deaths(cycle), on="seqn")


if __name__ == "__main__":
    people = pd.concat([person(cycle) for cycle in "CDGH"], ignore_index=True)
    people.to_parquet("data/people.parquet")
    print(people[people["age"] >= 50].groupby("cycle").agg(people=("died", "size"), deaths=("died", "sum"), months=("months", "median")).to_string())
