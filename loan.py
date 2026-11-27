#!/usr/bin/env python3
# Made in discord.gg/codeshare · astra-dev.com.tr
"""Fixed-rate loan calculator with amortization schedule."""
import argparse
import csv
import sys


def payment(principal, annual_rate, months):
    r = annual_rate / 100 / 12
    if r == 0:
        return principal / months
    return principal * r / (1 - (1 + r) ** -months)


def schedule(principal, annual_rate, months, extra=0.0):
    r = annual_rate / 100 / 12
    pay = payment(principal, annual_rate, months)
    bal, rows, m = principal, [], 0
    while bal > 0.005 and m < months:
        m += 1
        interest = bal * r
        princ = min(pay - interest + extra, bal)
        bal -= princ
        rows.append((m, interest + princ, princ, interest, max(bal, 0.0)))
    return pay, rows


def main():
    ap = argparse.ArgumentParser(description="Loan calculator")
    ap.add_argument("principal", type=float)
    ap.add_argument("rate", type=float, help="annual interest rate in percent")
    ap.add_argument("years", type=float)
    ap.add_argument("--extra", type=float, default=0.0, help="extra payment per month")
    ap.add_argument("--monthly", action="store_true", help="show every month")
    ap.add_argument("--csv", help="write schedule to CSV")
    a = ap.parse_args()
    months = round(a.years * 12)
    if a.principal <= 0 or months <= 0 or a.rate < 0:
        print("error: principal and term must be positive, rate >= 0")
        return 1

    pay, rows = schedule(a.principal, a.rate, months, a.extra)
    total_interest = sum(r[3] for r in rows)
    print(f"monthly payment : {pay:,.2f}" + (f" (+{a.extra:,.2f} extra)" if a.extra else ""))
    print(f"total interest  : {total_interest:,.2f}")
    print(f"total paid      : {a.principal + total_interest:,.2f}")
    if a.extra:
        _, base = schedule(a.principal, a.rate, months)
        saved = sum(r[3] for r in base) - total_interest
        print(f"paid off in     : {len(rows)} months ({months - len(rows)} early, {saved:,.2f} interest saved)")
    print()
    print(f"{'period':>7}{'payment':>14}{'principal':>14}{'interest':>14}{'balance':>16}")
    if a.monthly:
        view = rows
    else:
        view = []
        for y in range(0, len(rows), 12):
            chunk = rows[y:y + 12]
            view.append((y // 12 + 1, sum(c[1] for c in chunk), sum(c[2] for c in chunk),
                         sum(c[3] for c in chunk), chunk[-1][4]))
    for p, total, princ, interest, bal in view:
        print(f"{p:>7}{total:>14,.2f}{princ:>14,.2f}{interest:>14,.2f}{bal:>16,.2f}")

    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            wr.writerow(["month", "payment", "principal", "interest", "balance"])
            wr.writerows([(m, f"{t:.2f}", f"{p:.2f}", f"{i:.2f}", f"{b:.2f}") for m, t, p, i, b in rows])
        print(f"\nschedule written to {a.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
