"""Download the hotel booking demand data and write one clean CSV.

Source: Antonio, N., de Almeida, A. & Nunes, L. (2019). Hotel booking demand datasets.
Data in Brief, 22, 41-49. CC BY 4.0. doi:10.1016/j.dib.2018.11.126
Mirror used here: the TidyTuesday distribution of the same file.
"""
import pathlib
import urllib.request

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
URL = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"

KEEP = ["hotel", "is_canceled", "lead_time", "arrival_date_year", "arrival_date_month",
        "stays_in_weekend_nights", "stays_in_week_nights", "adults", "children", "babies",
        "market_segment", "distribution_channel", "is_repeated_guest",
        "previous_cancellations", "previous_bookings_not_canceled", "booking_changes",
        "deposit_type", "days_in_waiting_list", "customer_type", "adr",
        "required_car_parking_spaces", "total_of_special_requests", "reservation_status"]


def main() -> None:
    DATA.mkdir(exist_ok=True)
    raw = DATA / "hotels.csv"
    if not raw.exists():
        print(f"downloading {URL}")
        urllib.request.urlretrieve(URL, raw)

    df = pd.read_csv(raw)
    df = df[KEEP].copy()
    df["nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["revenue"] = (df["adr"] * df["nights"]).round(2)

    before = len(df)
    df = df[df["nights"] > 0]
    zero_nights = before - len(df)
    adr_out = int((df["adr"] > 1000).sum())
    df = df[df["adr"] <= 1000]

    df.to_csv(DATA / "hotel_bookings_clean.csv", index=False)
    print(f"{len(df):,} bookings kept ({zero_nights} zero-night rows and {adr_out} adr outliers removed)")
    print(f"cancellation rate: {df['is_canceled'].mean()*100:.2f}%")


if __name__ == "__main__":
    main()
