# Which bookings should the hotel protect itself against?

A hotel takes 118,674 bookings and 37.2% of them are cancelled. The rooms are held, the
calendar is closed against other guests, and the revenue never arrives. The question a
revenue manager has to answer is not "how many will cancel" but:

**Which bookings do I put a deposit on, knowing that every deposit rule also scares off
some guests who would have come?**

That is the decision this workbook is built around. It ends on one rule, with the price
of the rule stated in the same breath as its benefit.

## The stake

| | |
|---|---|
| Bookings analysed | 118,674 |
| Cancelled | 44,188 (37.2%) |
| Room-nights lost to cancellation | 154,216 (37.7% of all room-nights) |
| Revenue at risk | 16.72M of 42.72M (39.1%) |

The file is one booking per row with the arrival date, lead time (days between booking
and arrival), segment, deposit type, previous cancellations, special requests and the
average daily rate. The last column says whether the booking was cancelled.

## What I did

1. Two cleaning decisions, both written into `scripts/load_data.py`: 715 rows with zero
   nights are not stays and leave the denominator, and one row with an ADR of 5,400 is a
   data entry error that would distort every average.
2. Cut the data four ways to find where cancellations actually live: lead time, segment,
   season, and the three signals a reservation system already holds.
3. Tested five candidate deposit rules against each other on two numbers that matter:
   **how much of the cancelled revenue the rule protects**, and **how many bookings it
   touches**.
4. Built the workbook so the rule can be changed and the numbers move with it.

## What the numbers say

**Lead time is the driver.** The further ahead somebody books, the more likely they are
to walk away.

| Lead time | Bookings | Cancellation rate |
|---|---|---|
| 0-7 days | 19,290 | 9.7% |
| 8-30 | 18,863 | 28.0% |
| 31-90 | 29,458 | 37.8% |
| 91-180 | 26,402 | 44.8% |
| 181-365 | 21,516 | 55.5% |
| 365+ | 3,145 | 67.7% |

**Segment matters as much.** Group bookings cancel at 61.2%, online travel agents at
36-37%, direct bookings at 13.6-17.5%, corporate at 15-22%. The channel a booking comes
through carries more information than anything the guest typed.

**The quiet signals are the strongest.** A guest who made no special requests cancels at
48.0% against 22.1% for one who asked for something. A guest with a previous cancellation
on record cancels at 91.7%. Repeat guests cancel at 15.7%. None of that needs a model;
all of it is on the reservation screen before the guest arrives.

**And one warning the data gives about itself:** bookings marked "Non Refund" cancel at
99.4%. That is not a finding about deposits, it is how this file records cancellations on
non-refundable rates. Any analysis that treats deposit type as a predictor here is
reading its own labelling back. I left deposit type out of the rule for that reason.

## The recommendation

Put a deposit requirement, or a 48-hour confirmation call, on bookings that satisfy both
of these:

- **no special requests**, and
- **lead time over 90 days**

| | |
|---|---|
| Bookings touched | 32,475 (27.4%) |
| Cancellations caught | 47.0% of all cancellations |
| Cancelled revenue protected | 42.2% (about 7.1M) |
| Cancellation rate inside the rule | 64.0% |
| Cancellation rate outside it | 27.1% |

Adding group bookings to the same rule touches 33.3% of bookings and protects 46.1% of
the cancelled revenue, at a lower hit rate inside the group (59.3%). Both are defensible;
the tighter one is the one I would run first, because it touches fewer guests.

**What the rule costs, stated plainly:** a deposit rule will lose some bookings that
would have arrived and paid. This data cannot measure that loss, because it only contains
bookings that were made. That is the number to test with a controlled rollout on one
hotel for one season, and it is the first thing I would say in the meeting.

## What I would not claim

- **No causation on deposits.** The 99.4% figure for non-refundable bookings is a
  recording artefact, not proof that deposits cause cancellations.
- **ADR is in euros**, and this is Portuguese hotel data from 2015-2017. The revenue
  figures are a model of the file, not the hotels' accounts.
- **Cancellation rate is per booking**, not per guest: the file has no guest id, so a
  person who books three times counts three times.
- **Seasonality is real but small** compared with lead time: April to September runs
  37-42% against 30-34% in January, February and November.

## Files

```
scripts/load_data.py       downloads the file, cleans it, writes data/hotel_bookings_clean.csv
scripts/analysis.py        every table in this README, written to results/*.csv
scripts/build_workbook.py  builds hotel_cancellations.xlsx from the clean CSV
results/                   summary, lead time, segments, seasonality, signals, policies
data/README.md             the source, the licence and the two cleaning decisions
```

```bash
pip install -r requirements.txt
python scripts/load_data.py
python scripts/analysis.py
python scripts/build_workbook.py
```

Data: Antonio, N., de Almeida, A. & Nunes, L. (2019). *Hotel booking demand datasets.*
Data in Brief, 22, 41-49. CC BY 4.0. doi:10.1016/j.dib.2018.11.126

---

Islam Attia — data analyst working with SQL, Python, Excel and Power BI.
