#!/usr/bin/env python3
# Newtowne Art Gallery – Exercise 1.2 (Table 1.5)
# Standing offer: $900,000. Backward induction.

STANDING = 900_000

# Table 1.5 (probabilities of bids)
# amounts: 1M, 2M, 3M, 4M
BID_AMTS = [1_000_000, 2_000_000, 3_000_000, 4_000_000]
P1 = [0.0, 0.5, 0.5, 0.0]  # Monday
P2 = [0.0, 0.9, 0.0, 0.1]  # Tuesday
P3 = [0.7, 0.0, 0.0, 0.3]  # Wednesday

def expected_max(amounts, probs, cont_value):
    return sum(p * max(a, cont_value) for a, p in zip(amounts, probs))

def main():
    V3 = expected_max(BID_AMTS, P3, STANDING)
    V2 = expected_max(BID_AMTS, P2, V3)
    V1 = expected_max(BID_AMTS, P1, V2)

    print(f"Wednesday: accept any bid >= ${STANDING:,.0f}.  V3 = ${V3:,.0f}")
    print(f"Tuesday: accept any bid >= V3 (${V3:,.0f}).      V2 = ${V2:,.0f}")
    print(f"Monday: accept 3M, reject 2M (since V2={V2/1e6:.1f}M). V1 = ${V1:,.0f}")
    print("\nCanvas answers:\n (e) True\n (f) True\n (g) $2,600,000")

if __name__ == '__main__':
    main()
