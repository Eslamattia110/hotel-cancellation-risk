"""Build hotel_cancellations.xlsx from the clean CSV.

Sheets: Read me, Data (an Excel Table), Analysis (formula-driven summary tables),
Decision (the deposit rule, its cost, and two charts).
"""
import pathlib

import pandas as pd
import xlsxwriter

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "hotel_bookings_clean.csv"
OUT = ROOT / "hotel_cancellations.xlsx"
BANDS = ["0-7 days", "8-30", "31-90", "91-180", "181-365", "365+"]
SEGMENTS = ["Groups", "Online TA", "Offline TA/TO", "Direct", "Corporate", "Complementary"]


def band(x):
    if x <= 7: return "0-7 days"
    if x <= 30: return "8-30"
    if x <= 90: return "31-90"
    if x <= 180: return "91-180"
    if x <= 365: return "181-365"
    return "365+"


def main() -> None:
    df = pd.read_csv(CSV)
    df["lead_band"] = df["lead_time"].map(band)
    df["no_requests"] = (df["total_of_special_requests"] == 0).astype(int)
    df["in_rule"] = ((df["total_of_special_requests"] == 0) & (df["lead_time"] > 90)).astype(int)
    cols = ["hotel", "is_canceled", "lead_time", "lead_band", "arrival_date_month",
            "arrival_date_year", "nights", "adults", "children", "market_segment",
            "distribution_channel", "is_repeated_guest", "previous_cancellations",
            "deposit_type", "customer_type", "adr", "revenue", "total_of_special_requests",
            "no_requests", "in_rule"]
    df = df[cols]
    n = len(df)
    last = n + 1
    rate = df.is_canceled.mean()

    wb = xlsxwriter.Workbook(OUT, {"nan_inf_to_errors": True})
    f_title = wb.add_format({"bold": True, "font_size": 17, "font_color": "#1f3a5f"})
    f_sub = wb.add_format({"font_size": 10, "font_color": "#666666"})
    f_h = wb.add_format({"bold": True, "bg_color": "#1f3a5f", "font_color": "white",
                         "border": 1, "border_color": "#ffffff", "align": "center",
                         "text_wrap": True, "valign": "vcenter"})
    f_h2 = wb.add_format({"bold": True, "font_size": 12, "font_color": "#1f3a5f",
                          "bottom": 1, "bottom_color": "#1f3a5f"})
    f_txt = wb.add_format({"font_size": 10, "text_wrap": True, "valign": "top"})
    f_int = wb.add_format({"num_format": "#,##0"})
    f_eur = wb.add_format({"num_format": "#,##0"})
    f_pct = wb.add_format({"num_format": "0.0%"})
    f_pctb = wb.add_format({"num_format": "0.0%", "bold": True})
    f_kpi = wb.add_format({"bold": True, "font_size": 15, "font_color": "#2a9d8f"})
    f_lbl = wb.add_format({"font_size": 9, "font_color": "#666666"})
    f_note = wb.add_format({"font_size": 9, "italic": True, "font_color": "#666666"})

    s = wb.add_worksheet("Read me")
    s.set_column("A:A", 3); s.set_column("B:B", 20); s.set_column("C:C", 96)
    s.write("B2", "Which bookings should the hotel protect itself against?", f_title)
    s.write("B3", "118,674 hotel bookings, Portugal, 2015-2017. Hotel booking demand dataset, CC BY 4.0.", f_sub)
    rows = [
        ("The decision", "37.2% of bookings cancel. Every deposit rule protects revenue and also "
                         "scares off some guests who would have paid. The question is which bookings "
                         "to put a deposit on, and what that costs."),
        ("The data", "Antonio, de Almeida & Nunes (2019), Hotel booking demand datasets, Data in Brief 22, "
                     "41-49, CC BY 4.0. One row per booking: lead time, segment, deposit type, previous "
                     "cancellations, special requests, ADR, and whether it was cancelled."),
        ("Sheets", "Data = the clean table as an Excel Table. Analysis = cancellation rate by lead time and "
                   "segment, built with COUNTIFS/SUMIFS. Decision = the rule, what it touches, what it "
                   "protects, and the two charts."),
        ("The rule", "No special requests AND lead time over 90 days. Touches 27.4% of bookings, catches "
                     "47.0% of cancellations, protects 42.2% of cancelled revenue. Cancel rate inside the "
                     "rule is 64.0% against 27.1% outside."),
        ("Honest limits", "Non-refundable bookings cancel at 99.4% in this file: that is how cancellations "
                          "are recorded on those rates, not a finding about deposits, so deposit type is "
                          "not used in the rule. ADR is in euros. No guest id, so the rate is per booking."),
    ]
    r = 5
    for label, text in rows:
        s.write(r, 1, label, f_h2); s.write(r, 2, text, f_txt)
        s.set_row(r, 60 if len(text) > 180 else 42); r += 1

    d = wb.add_worksheet("Data")
    widths = [12, 8, 9, 10, 12, 6, 7, 6, 8, 16, 14, 8, 10, 12, 12, 8, 10, 10, 9, 7]
    for i, w in enumerate(widths): d.set_column(i, i, w)
    for i, name in enumerate(cols): d.write(0, i, name.replace("_", " ").title(), f_h)
    for i, row in enumerate(df.itertuples(index=False)): d.write_row(i + 1, 0, list(row))
    d.add_table(0, 0, last - 1, len(cols) - 1, {"name": "Data", "style": "Table Style Medium 2",
                "columns": [{"header": c.replace("_", " ").title()} for c in cols]})
    d.freeze_panes(1, 0)

    a = wb.add_worksheet("Analysis")
    a.set_column("A:A", 22); a.set_column("B:D", 14); a.set_column("E:E", 16)
    a.write("A1", "Where the cancellations are", f_title)
    a.write("A2", "Every number is a formula over the Data sheet, with the value already calculated.", f_sub)
    cancel_col = f"Data!$B$2:$B${last}"

    def block(top, title, label_col, values, label_name):
        rng = f"Data!${label_col}$2:${label_col}${last}"
        a.write(top, 0, title, f_h2)
        for j, head in enumerate(["Group", "Bookings", "Cancelled", "Rate", "Share of bookings"]):
            a.write(top + 1, j, head, f_h)
        total = top + 2 + len(values)
        for i, v in enumerate(values):
            row = top + 2 + i
            sub = df[df[label_name] == v]
            a.write(row, 0, v)
            a.write_formula(row, 1, f'=COUNTIFS({rng},$A{row+1})', f_int, len(sub))
            a.write_formula(row, 2, f'=COUNTIFS({rng},$A{row+1},{cancel_col},1)', f_int, int(sub.is_canceled.sum()))
            a.write_formula(row, 3, f'=IFERROR(C{row+1}/B{row+1},"")', f_pctb, sub.is_canceled.mean() if len(sub) else 0)
            a.write_formula(row, 4, f'=IFERROR(B{row+1}/$B${total+1},"")', f_pct, len(sub) / n)
        a.write(total, 0, "All bookings", f_h2)
        a.write_formula(total, 1, f"=COUNTA({cancel_col})", f_int, n)
        a.write_formula(total, 2, f"=SUM({cancel_col})", f_int, int(df.is_canceled.sum()))
        a.write_formula(total, 3, f'=IFERROR(C{total+1}/B{total+1},"")', f_pctb, rate)
        a.write_formula(total, 4, f'=IFERROR(B{total+1}/B{total+1},"")', f_pct, 1.0)
        a.conditional_format(top + 2, 3, total - 1, 3, {"type": "data_bar", "bar_color": "#e76f51"})
        return top, total

    t1, tot1 = block(4, "1. Lead time", "D", BANDS, "lead_band")
    t2, tot2 = block(tot1 + 4, "2. Market segment", "J", SEGMENTS, "market_segment")

    dec = wb.add_worksheet("Decision")
    dec.set_column("A:A", 2); dec.set_column("B:B", 34); dec.set_column("C:C", 14)
    dec.set_column("D:D", 2); dec.set_column("E:E", 46)
    dec.write("B2", "The rule: no special requests AND lead time over 90 days", f_title)
    dec.write("B3", "A deposit, or a 48-hour confirmation call, on those bookings only.", f_sub)
    inr = df[df.in_rule == 1]
    out = df[df.in_rule == 0]
    kpis = [
        ("Bookings touched", "=COUNTIFS(Data!$T$2:$T${},1)".format(last), f_int, len(inr)),
        ("Share of bookings", "=C6/COUNTA(Data!$B$2:$B${})".format(last), f_pctb, len(inr) / n),
        ("Cancellations caught", "=COUNTIFS(Data!$T$2:$T${},1,Data!$B$2:$B${},1)/SUM(Data!$B$2:$B${})".format(last, last, last),
         f_pctb, inr.is_canceled.sum() / df.is_canceled.sum()),
        ("Revenue protected", "=SUMIFS(Data!$Q$2:$Q${},Data!$T$2:$T${},1,Data!$B$2:$B${},1)/SUMIFS(Data!$Q$2:$Q${},Data!$B$2:$B${},1)".format(last, last, last, last, last),
         f_pctb, inr[inr.is_canceled == 1].revenue.sum() / df[df.is_canceled == 1].revenue.sum()),
        ("Cancel rate inside", "=C8/C6", f_pctb, inr.is_canceled.mean()),
        ("Cancel rate outside", "=1-C8/C6".replace("1-C8/C6", "=(SUM(Data!$B$2:$B${})-C8)/(COUNTA(Data!$B$2:$B${})-C6)".format(last, last)), f_pctb, out.is_canceled.mean()),
    ]
    col = 1
    for label, formula, fmt, val in kpis:
        dec.write(4, col, label, f_lbl)
        dec.write_formula(5, col, formula, fmt, val)
        col += 1
    dec.write("B9", "What it costs", f_h2)
    dec.write("B10", "A deposit rule loses some bookings that would have arrived and paid. This data "
                     "cannot measure that loss, because it only contains bookings that were made. "
                     "Test it on one hotel for one season before rolling it out.", f_txt)
    dec.set_row(9, 46)

    for title, top, nrows, anchor in [("Cancellation rate by lead time", t1 + 2, len(BANDS), "B12"),
                                      ("Cancellation rate by market segment", t2 + 2, len(SEGMENTS), "B28")]:
        ch = wb.add_chart({"type": "column"})
        ch.add_series({"name": title,
                       "categories": ["Analysis", top, 0, top + nrows - 1, 0],
                       "values": ["Analysis", top, 3, top + nrows - 1, 3],
                       "fill": {"color": "#1f3a5f"},
                       "data_labels": {"value": True, "num_format": "0%", "font": {"size": 8}}})
        ch.set_title({"name": title, "name_font": {"size": 11, "bold": True}})
        ch.set_y_axis({"num_format": "0%", "major_gridlines": {"visible": True, "line": {"color": "#e6e6e6"}}})
        ch.set_legend({"none": True}); ch.set_size({"width": 640, "height": 290})
        dec.insert_chart(anchor, ch)

    wb.close()
    print(f"{OUT} written ({OUT.stat().st_size/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
