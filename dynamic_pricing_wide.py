#!/usr/bin/env python3
"""
Two-period dynamic pricing for tee times (wide-format input).

Expected columns in the Parquet file:
- price             : numeric price level
- mon_purchases     : 0/1 (or 0/1-like) purchase outcomes for Monday at that price
- tues_purchases    : 0/1 (or 0/1-like) purchase outcomes for Tuesday at that price

Logic:
1) Convert the wide table (Mon/Tue columns) into a long table with rows (Day, price, purchased).
2) Estimate conversion probabilities p(Day, price) as the mean of 'purchased'.
3) Solve the 2-period single-unit DP:
   V2 = max_p   p_Tue(price) * price
   V1 = max_p [ p_Mon(price) * price + (1 - p_Mon(price)) * V2 ]
4) Print optimal Tuesday/Monday prices and values as JSON.
"""

import argparse
import json
import sys
import pandas as pd

def load_wide_parquet(path: str) -> pd.DataFrame:
    df = pd.read_parquet(path)
    required = {"price", "mon_purchases", "tues_purchases"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}. Found: {list(df.columns)}")
    return df

def wide_to_long(df: pd.DataFrame) -> pd.DataFrame:
    """Convert wide (price, mon_purchases, tues_purchases) to long (Day, price, purchased)."""
    mon = df[["price", "mon_purchases"]].rename(columns={"mon_purchases": "purchased"})
    mon["Day"] = "Mon"
    tue = df[["price", "tues_purchases"]].rename(columns={"tues_purchases": "purchased"})
    tue["Day"] = "Tue"
    long_df = pd.concat([mon, tue], ignore_index=True)
    # force numeric types
    long_df["price"] = pd.to_numeric(long_df["price"])
    long_df["purchased"] = pd.to_numeric(long_df["purchased"])
    return long_df

def probabilities_by_day_price(long_df: pd.DataFrame) -> pd.DataFrame:
    """Return table with columns: Day ∈ {Mon,Tue}, price, prob ∈ [0,1]."""
    prob = (
        long_df.groupby(["Day", "price"], as_index=False)["purchased"]
        .mean()
        .rename(columns={"purchased": "prob"})
    )
    return prob

def solve_two_period(prob_table: pd.DataFrame):
    """Return (best_price_tuesday, V2, best_price_monday, V1)."""
    tue = prob_table[prob_table["Day"] == "Tue"].copy()
    mon = prob_table[prob_table["Day"] == "Mon"].copy()
    if tue.empty or mon.empty:
        raise ValueError(f"Need both Monday and Tuesday rows. Got sizes: Mon={len(mon)}, Tue={len(tue)}")

    # Tuesday optimization
    tue["rev"] = tue["prob"] * tue["price"]
    idx2 = tue["rev"].idxmax()
    p2 = float(tue.loc[idx2, "price"])
    V2 = float(tue.loc[idx2, "rev"])

    # Monday optimization
    mon["rev"] = mon["prob"] * mon["price"] + (1 - mon["prob"]) * V2
    idx1 = mon["rev"].idxmax()
    p1 = float(mon.loc[idx1, "price"])
    V1 = float(mon.loc[idx1, "rev"])

    return p2, V2, p1, V1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="Path to prices.parquet (wide format)")
    ap.add_argument("--save-probs", help="Optional path to save the probability table as CSV")
    args = ap.parse_args()

    df_wide = load_wide_parquet(args.file)
    df_long = wide_to_long(df_wide)
    probs = probabilities_by_day_price(df_long)
    if args.save_probs:
        probs.to_csv(args.save_probs, index=False)

    p2, V2, p1, V1 = solve_two_period(probs)

    out = {
        "optimal_price_tuesday": round(p2, 2),
        "optimal_price_monday": round(p1, 2),
        "value_tuesday_V2": round(V2, 2),
        "wtp_ticket_V1": round(V1, 2),
    }
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
