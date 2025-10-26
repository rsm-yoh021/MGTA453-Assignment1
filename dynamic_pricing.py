#!/usr/bin/env python3
"""Two-period dynamic pricing using historical purchase data (prices.parquet).

We estimate empirical conversion probabilities p(day, price) with Laplace smoothing,
then solve a single-unit dynamic program:
  V2 = max_p [ p2(p) * price ]
  V1 = max_p [ p1(p) * price + (1 - p1(p)) * V2 ]

Inputs (auto-detected with aliases):
- day: one of {day, Day, weekday}; values like {Mon, Monday, 1} or {Tue, Tuesday, 2}
- price: one of {price, Price, p}
- purchases & visits: one of {purchases,y,sold,purchase_count} and {visits,n,trials,exposures}
OR binary-row format with a column {purchased,sold_flag,buy,converted} ∈ {0,1}.

Usage:
  python dynamic_pricing.py --file prices.parquet

Outputs:
  - Prints optimal Tuesday and Monday price, and WTP (=V1).
  - Saves a JSON file 'dynamic_results.json'.
"""
import argparse, json
import pandas as pd

ALIASES = {
    "day": ["day", "Day", "weekday"],
    "price": ["price", "Price", "p"],
    "purchases": ["purchases", "y", "sold", "purchase_count"],
    "visits": ["visits", "n", "trials", "exposures"],
    "purchased_flag": ["purchased", "sold_flag", "buy", "converted"]
}

def find_col(df, keys):
    for k in keys:
        if k in df.columns:
            return k
    return None

def normalize_day(x):
    s = str(x).lower()
    if s.startswith("mon") or s == "1": return "Mon"
    if s.startswith("tue") or s == "2": return "Tue"
    return str(x)

def conversions_by_price_day(df):
    day_col = find_col(df, ALIASES["day"])
    price_col = find_col(df, ALIASES["price"])
    if day_col is None or price_col is None:
        raise ValueError("Could not find 'day' or 'price' columns.")

    pur_col = find_col(df, ALIASES["purchases"])
    vis_col = find_col(df, ALIASES["visits"])

    if pur_col is not None and vis_col is not None:
        g = df[[day_col, price_col, pur_col, vis_col]].copy()
        g["Day"] = g[day_col].map(normalize_day)
        g["price"] = pd.to_numeric(g[price_col])
        g["purch"] = pd.to_numeric(g[pur_col])
        g["vis"] = pd.to_numeric(g[vis_col])
        grouped = g.groupby(["Day","price"], as_index=False).sum()
        grouped["prob"] = (grouped["purch"] + 1) / (grouped["vis"] + 2)  # Laplace smoothing
        return grouped[["Day","price","prob"]]

    flag = find_col(df, ALIASES["purchased_flag"])
    if flag is not None:
        g = df[[day_col, price_col, flag]].copy()
        g["Day"] = g[day_col].map(normalize_day)
        g["price"] = pd.to_numeric(g[price_col])
        g["flag"] = pd.to_numeric(g[flag])
        grouped = g.groupby(["Day","price"], as_index=False).agg(prob=("flag","mean"))
        # light smoothing with Jeffreys prior
        grouped["prob"] = (grouped["prob"]*len(g) + 1) / (len(g) + 2)
        return grouped[["Day","price","prob"]]

    raise ValueError("Could not detect purchases/visits or purchased_flag columns.")

def solve_two_period(prob_table):
    tue = prob_table[prob_table["Day"]=="Tue"].copy()
    mon = prob_table[prob_table["Day"]=="Mon"].copy()
    if tue.empty or mon.empty:
        raise ValueError("Need data for both Mon and Tue.")

    tue["rev"] = tue["prob"] * tue["price"]
    p2 = float(tue.loc[tue["rev"].idxmax(), "price"]
              )
    V2 = float(tue["rev"].max())

    mon["rev"] = mon["prob"] * mon["price"] + (1 - mon["prob"]) * V2
    p1 = float(mon.loc[mon["rev"].idxmax(), "price"]
              )
    V1 = float(mon["rev"].max())

    return p2, V2, p1, V1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="Path to prices.parquet")
    args = ap.parse_args()

    df = pd.read_parquet(args.file)
    table = conversions_by_price_day(df)
    p2, V2, p1, V1 = solve_two_period(table)

    out = {
        "optimal_price_tuesday": round(p2, 2),
        "optimal_price_monday": round(p1, 2),
        "value_tuesday_V2": round(V2, 2),
        "wtp_ticket_V1": round(V1, 2)
    }
    print(json.dumps(out, indent=2))
    with open("dynamic_results.json", "w") as f:
        json.dump(out, f, indent=2)

if __name__ == "__main__":
    main()
