"""The analysis behind the workbook and the README.

One question: which bookings should the hotel protect itself against, and what does
that protection cost in bookings touched? Every table here is written to results/ so
the numbers in the README can be traced to a file.
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "hotel_bookings_clean.csv"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def main() -> None:
    df = pd.read_csv(DATA)
    canc = df[df.is_canceled == 1]

    summary = pd.DataFrame([
        ("bookings", len(df)),
        ("cancelled", int(df.is_canceled.sum())),
        ("cancellation_rate_pct", round(df.is_canceled.mean() * 100, 2)),
        ("room_nights", int(df.nights.sum())),
        ("cancelled_room_nights", int(canc.nights.sum())),
        ("cancelled_nights_share_pct", round(canc.nights.sum() / df.nights.sum() * 100, 1)),
        ("revenue_total", round(df.revenue.sum())),
        ("revenue_cancelled", round(canc.revenue.sum())),
        ("revenue_at_risk_pct", round(canc.revenue.sum() / df.revenue.sum() * 100, 1)),
        ("average_daily_rate", round(df.adr.mean(), 2)),
        ("median_nights", float(df.nights.median())),
    ], columns=["metric", "value"])
    summary.to_csv(OUT / "00_summary.csv", index=False)

    bands = pd.cut(df.lead_time, [-1, 7, 30, 90, 180, 365, 1000],
                   labels=["0-7 days", "8-30", "31-90", "91-180", "181-365", "365+"])
    lead = (df.groupby(bands, observed=True)
              .agg(bookings=("is_canceled", "size"),
                   cancelled=("is_canceled", "sum"),
                   revenue_at_risk=("revenue", lambda s: round(s[df.loc[s.index, "is_canceled"] == 1].sum()))))
    lead["cancellation_rate_pct"] = (lead.cancelled / lead.bookings * 100).round(1)
    lead = lead.reset_index().rename(columns={"lead_time": "lead_time_band"})
    lead.to_csv(OUT / "01_lead_time.csv", index=False)

    seg = (df.groupby(["market_segment", "hotel"], observed=True)
             .agg(bookings=("is_canceled", "size"), cancelled=("is_canceled", "sum")))
    seg["cancellation_rate_pct"] = (seg.cancelled / seg.bookings * 100).round(1)
    seg = seg.reset_index().sort_values("cancellation_rate_pct", ascending=False)
    seg = seg[seg.bookings >= 100]
    seg.to_csv(OUT / "02_segments.csv", index=False)

    month = (df.groupby("arrival_date_month", observed=True)
               .agg(bookings=("is_canceled", "size"), cancelled=("is_canceled", "sum")))
    month["cancellation_rate_pct"] = (month.cancelled / month.bookings * 100).round(1)
    month = month.reindex(MONTHS).reset_index().rename(columns={"index": "month"})
    month.to_csv(OUT / "03_seasonality.csv", index=False)

    signals = []
    def add(name, mask):
        sub = df[mask]
        signals.append((name, int(mask.sum()), round(mask.mean() * 100, 1),
                        round(sub.is_canceled.mean() * 100, 1),
                        round(sub[sub.is_canceled == 1].revenue.sum() / canc.revenue.sum() * 100, 1)))
    add("previous cancellation on record", df.previous_cancellations >= 1)
    add("repeat guest", df.is_repeated_guest == 1)
    add("no special requests made", df.total_of_special_requests == 0)
    add("lead time over 90 days", df.lead_time > 90)
    add("no deposit taken", df.deposit_type == "No Deposit")
    add("group booking", df.market_segment == "Groups")
    pd.DataFrame(signals, columns=["signal", "bookings", "share_of_bookings_pct",
                                   "cancellation_rate_pct", "share_of_cancelled_revenue_pct"]
                 ).to_csv(OUT / "04_signals.csv", index=False)

    policies = [
        ("previous cancellation on record", df.previous_cancellations >= 1),
        ("group bookings", df.market_segment == "Groups"),
        ("no special requests and lead time over 90 days",
         (df.total_of_special_requests == 0) & (df.lead_time > 90)),
        ("no requests, lead over 90 days, not a repeat guest",
         (df.total_of_special_requests == 0) & (df.lead_time > 90) & (df.is_repeated_guest == 0)),
        ("that rule plus group bookings",
         ((df.total_of_special_requests == 0) & (df.lead_time > 90) & (df.is_repeated_guest == 0))
         | (df.market_segment == "Groups")),
    ]
    rows = []
    for name, mask in policies:
        sub = df[mask]
        rows.append((name, int(mask.sum()), round(mask.mean() * 100, 1),
                     round(sub.is_canceled.sum() / canc.shape[0] * 100, 1),
                     round(sub[sub.is_canceled == 1].revenue.sum() / canc.revenue.sum() * 100, 1),
                     round(sub.is_canceled.mean() * 100, 1),
                     round(df[~mask].is_canceled.mean() * 100, 1)))
    pd.DataFrame(rows, columns=["policy", "bookings_touched", "share_of_bookings_pct",
                                "share_of_cancellations_caught_pct",
                                "share_of_cancelled_revenue_protected_pct",
                                "cancel_rate_inside_pct", "cancel_rate_outside_pct"]
                 ).to_csv(OUT / "05_policies.csv", index=False)

    for f in sorted(OUT.glob("*.csv")):
        print(f"\n== {f.name}")
        print(pd.read_csv(f).to_string(index=False))


if __name__ == "__main__":
    main()
