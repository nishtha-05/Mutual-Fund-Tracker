# Mutual Fund Tracker

A small Python project that collects the daily prices (NAVs) of Indian mutual funds from AMFI, keeps them in a database, and shows how funds did over the last 90 days compared with similar funds.



## Why I built it

A lot of people pick a mutual fund by looking at one number, usually last year's return. That number doesn't show how the fund moved recently, or whether it is ahead of or behind funds like it. I wanted to see that for myself, using real data that changes every day instead of a file I download once.

## What it does

1. Downloads the daily NAV file that AMFI publishes.
2. Parses it. The file is plain text with category names and fund house names on their own lines between the data rows, so a normal CSV reader doesn't work.
3. Cleans it (prices to numbers, dates to real dates) and saves it into a SQLite database. A fund can only have one row per date, so running the script twice doesn't create duplicates.
4. Downloads the last 90 days of past prices once (a backfill), so there is history to work with.
5. Picks the funds that can fairly be compared, calculates each one's 90-day return, and compares it with its category average.
6. Shows the results in a Streamlit dashboard: summary numbers, a bar chart of average return by category, a line chart for any fund, and a sortable table.

```
AMFI website
   |  download
   v
raw text -> parse -> clean -> SQLite (funds.db)
                                  |
                       analysis.py (filter, returns, category comparison)
                                  |
                       Streamlit dashboard (app.py)
```

## How the analysis works

I only compare funds that are:

Active - About 5,900 of the roughly 14,500 schemes in AMFI's daily file stopped publishing years ago but are still listed with an old price.
Direct plans - Direct and Regular plans have different fees, so their returns aren't comparable.
Growth option - Dividend (IDCW) funds pay money out, and each payout lowers the NAV, which looks like a loss when it isn't.

The 90-day return is the latest NAV divided by the NAV at the start of the window, minus one.

Each fund is compared with the average of its category. I found that some categories mix very different funds. For example, one fund of funds category had silver funds down about 26% and US stock funds up about 11% to 17%, so its average meant nothing. For each category I measure how spread out the returns are (the standard deviation). If the spread is above 3 percentage points, the dashboard shows the fund's return but leaves the "vs category" columns empty. The 3 is a judgement call that I picked by looking at the data.

In my run at the end of November 2026, 1,681 funds were analysed across 48 categories, and 914 of those funds were in categories where the comparison is fair. Large cap funds averaged about 3.4% over the quarter, while mid cap and small cap funds averaged about 3% lower.

## Run it yourself

You need Python 3 and Git. These commands are for Windows PowerShell.

```
git clone https://github.com/nishtha-05/Mutual-Fund-Tracker.git
cd Mutual-Fund-Tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Then, in this order:

```
python fetch_data.py     # creates funds.db and saves today's prices
python backfill.py       # downloads the last 90 days (takes a few minutes)
streamlit run app.py     # opens the dashboard in your browser
```

The database file isn't in this repository, so you build your own by running the first two commands. To add a new day's prices later, run `python fetch_data.py` again. To check what's in the database, run `python check_db.py`.

## Files

| File | What it does |
|---|---|
| `fetch_data.py` | Downloads, parses, cleans, saves and loads the data. The daily update runs this file. |
| `backfill.py` | Downloads the last 90 days of history in 30-day pieces. |
| `analysis.py` | Filters funds, calculates returns, compares each fund with its category. |
| `app.py` | The Streamlit dashboard. |
| `check_db.py` | Prints row counts so I can check the database. |
| `requirements.txt` | The Python libraries the project needs. |

## Things that surprised me

- The real file had 8 fields per row, not the 6 I assumed from the description. I now check my assumptions against the real data first.
- AMFI's daily file and its history file have the same number of fields but in a different order. Using one parser on both would have put wrong values in the wrong columns without any error, so there are two parsers.
- The category a fund belongs to is written in several different ways, so the same category can show up under two names. I merged the common ones.

## Limits

- Only funds that still exist are included, so the results can look better than reality (survivorship bias).
- Ninety days is a short time to judge a fund. The database keeps everything, so longer windows are possible.
- Some filters rely on names (plan, option, segregated portfolios), so a few odd rows can get through.
- The parsers read columns by position. If AMFI changes the file layout, they could read it wrongly without warning.
- I run the daily update by hand. The dashboard runs on my own computer and is not published yet.
- It doesn't use fees, risk or a benchmark index.

## What I'd like to add

- Run the daily update automatically.
- Read columns by header name, and stop with an error if the header changes.
- Longer time windows and a risk measure.
- Compare funds with their benchmark index.
- Publish the dashboard.

## Data

The prices come from [AMFI India](https://www.amfiindia.com). The address I use for past prices came from a third-party package's documentation, and I confirmed it works by testing it. It is not an officially documented API.

This is a learning project. It is not investment advice, and past returns don't predict future ones.
