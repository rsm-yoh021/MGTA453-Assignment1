#!/usr/bin/env python3
import argparse

def emv_wait(p_open_storm, storm_prior=0.5, open_payoff=30000, closed_emv=-15000):
    """EMV for 'Wait' (air) with given p_open|storm.
    Defaults follow the class summary: prior storm 0.5; if closed → choose MAF (EMV=-15k).
    """
    return 0.5 * open_payoff + 0.5 * (p_open_storm * open_payoff + (1 - p_open_storm) * closed_emv)

def main():
    parser = argparse.ArgumentParser(description="Kendall Crab & Lobster EMV calculator")
    parser.add_argument("--p", type=float, default=None, help="p_open|storm (e.g., 0.60 or 0.50). If omitted, prints both.")
    args = parser.parse_args()

    EMV_TRUCK = 20250
    EMV_CANCEL = -34500

    def summarize(p):
        ew = emv_wait(p)
        best = max([('Wait', ew), ('Truck', EMV_TRUCK), ('Cancel', EMV_CANCEL)], key=lambda x: x[1])
        print(f"p_open|storm={p:.2f} -> EMV_wait=${ew:,.0f}, EMV_truck=${EMV_TRUCK:,.0f}, EMV_cancel=${EMV_CANCEL:,.0f} | Best: {best[0]} (${best[1]:,.0f})")

    if args.p is None:
        for p in (0.60, 0.50):
            summarize(p)
    else:
        summarize(args.p)

if __name__ == '__main__':
    main()
