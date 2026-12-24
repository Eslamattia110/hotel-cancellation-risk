# Data folder

Nothing here is committed. `python scripts/load_data.py` rebuilds it.

- `hotels.csv` - the original download (TidyTuesday distribution of Antonio et al. 2019,
  CC BY 4.0, doi:10.1016/j.dib.2018.11.126)
- `hotel_bookings_clean.csv` - the 24 columns this project uses, plus nights and revenue

Two cleaning decisions, both in `load_data.py`:

- 715 rows have zero nights. A booking with no stay is not a stay, so it leaves the
  denominator instead of counting as a booking that did not cancel.
- One row has an ADR of 5,400. That is a data entry error and it would move every average,
  so it is dropped.

Result: 118,674 bookings, 37.2% cancelled, 42.7M revenue in the file, 16.7M of it on
bookings that cancelled.
