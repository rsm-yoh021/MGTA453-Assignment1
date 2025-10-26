# MGTA 453 – Assignment 1 Scripts

This repo contains three small, self-contained Python programs you can push to GitHub and run on the server:

1. **`kcl_emv_helper.py`** – Kendall Crab & Lobster EMV calculator for the new Logan policy.
2. **`newtowne_solver.py`** – Solves Exercise 1.2 (Newtowne) using Table 1.5.
3. **`dynamic_pricing.py`** – Two-period dynamic pricing for tee times using `prices.parquet`.

## Environment
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 1) Kendall Crab & Lobster
```bash
python kcl_emv_helper.py                 # prints results for 0.60 and 0.50
python kcl_emv_helper.py --p 0.55        # any other value
```

Defaults (from class summary):
- Prior storm = 0.5
- Open payoff = $30,000
- If closed → choose MAF: EMV = -$15,000
- Truck EMV = $20,250
- Cancel = -$34,500

## 2) Newtowne Art Gallery
```bash
python newtowne_solver.py
```

Standing offer $900,000. Table 1.5 is hard-coded. Output includes
acceptance rules and EMV = $2,600,000.

## 3) Dynamic pricing
Place `prices.parquet` in the same folder.

```bash
python dynamic_pricing.py --file prices.parquet
```

Auto-detected columns (with aliases):
- day: {day, Day, weekday}
- price: {price, Price, p}
- purchases & visits: {purchases/y/sold/purchase_count} and {visits/n/trials/exposures}
- OR a binary row format with {purchased/sold_flag} ∈ {0,1}.

The script computes smoothed conversion rates per (day, price) and solves:
- Tuesday: maximize E[revenue] = p2 * price
- Monday: maximize p1*price + (1-p1)*V2

Outputs JSON: `dynamic_results.json` with optimal prices and WTP (= V1).
