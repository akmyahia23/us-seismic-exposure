"""Command line.

    python -m exposure fetch --start 1975-01-01 --end 2025-12-31 --minmag 5 --out data
    python -m exposure report data/usgs_events_m5.0_1975-01-01_2025-12-31.csv --out results
"""
import argparse
import os

import pandas as pd

from .core import REGIONS, assign, by_state, fetch_region


def cmd_fetch(a):
    parts = []
    for region in REGIONS:
        df = fetch_region(region, a.start, a.end, a.minmag)
        print(f"{region:13s} {len(df):5d} events returned")
        parts.append(df)
    allv = pd.concat(parts, ignore_index=True)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"usgs_events_m{a.minmag:.1f}_{a.start}_{a.end}.csv")
    allv.to_csv(path, index=False)
    print("saved", path)


def cmd_report(a):
    df = assign(pd.read_csv(a.events))
    os.makedirs(a.out, exist_ok=True)
    t = by_state(df)
    t.to_csv(os.path.join(a.out, "events_by_state.csv"), index=False)
    un = df[df["state"].isna()]
    un[["time", "latitude", "longitude", "mag", "place", "query_region"]].to_csv(os.path.join(a.out, "unassigned_events.csv"), index=False)
    print(f"events in catalog extract: {len(df)}   assigned to a U.S. state: {df['state'].notna().sum()}   unassigned: {len(un)}")
    print(f"states with at least one event: {len(t)}")
    print(t.to_string(index=False))
    dec = df.dropna(subset=["state"]).assign(decade=lambda d: (d["year"] // 10) * 10)
    by_dec = dec.groupby("decade").agg(events=("id", "count"), states=("state", "nunique"))
    by_dec.to_csv(os.path.join(a.out, "events_by_decade.csv"))
    print("\nby decade:"); print(by_dec.to_string())
    outside = dec[~dec["state"].isin(["CA", "AK", "HI"])]
    print(f"\nevents outside California, Alaska and Hawaii: {len(outside)} in {outside['state'].nunique()} states")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="exposure")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch"); p.add_argument("--start", default="1975-01-01"); p.add_argument("--end", default="2025-12-31")
    p.add_argument("--minmag", type=float, default=5.0); p.add_argument("--out", default="data"); p.set_defaults(func=cmd_fetch)
    p = sub.add_parser("report"); p.add_argument("events"); p.add_argument("--out", default="results"); p.set_defaults(func=cmd_report)
    a = ap.parse_args(argv); a.func(a)


if __name__ == "__main__":
    main()
