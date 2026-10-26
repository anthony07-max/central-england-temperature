"""Parse the raw HadCET text files into tidy CSVs.

-99.9 marks a missing value. Years that are not complete are flagged so the
analysis only uses full years for annual statistics.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def monthly() -> pd.DataFrame:
    lines = (RAW / "meantemp_monthly_totals.txt").read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip().startswith("Year"))
    rows = [l.split() for l in lines[start + 1:] if l.strip()]
    df = pd.DataFrame(rows, columns=["year"] + MONTHS + ["annual"]).astype(float)
    df = df.replace(-99.9, np.nan)
    df["year"] = df["year"].astype(int)
    df["complete"] = df[MONTHS].notna().all(axis=1)
    return df


def daily(kind: str) -> pd.Series:
    df = pd.read_csv(RAW / f"{kind}temp_daily_totals.txt", sep=r"\s+", header=0,
                     names=["date", kind])
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    df[kind] = df[kind].replace(-99.9, np.nan)
    return df.set_index("date")[kind]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m = monthly()
    m.to_csv(OUT / "cet_monthly.csv", index=False)
    d = pd.concat([daily("mean"), daily("min"), daily("max")], axis=1).rename_axis("date").reset_index()
    d.to_csv(OUT / "cet_daily.csv", index=False)
    print(f"monthly: {m.year.min()}-{m.year.max()} ({m.complete.sum()} complete years)")
    print(f"daily: {d.date.min().date()} to {d.date.max().date()}, {len(d):,} rows")


if __name__ == "__main__":
    main()
