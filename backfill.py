import time
from datetime import date, timedelta
from fetch_data import (fetch_history_text, parse_history_text, clean_nav_df,
                        load_from_db, attach_fund_details, init_db, save_to_db,
                        make_date_ranges)


def backfill(days_back=90, chunk_days=30):
    init_db()
    lookup = load_from_db()
    end = date.today() - timedelta(days=1)
    total = 0

    for from_date, to_date in make_date_ranges(end, days_back, chunk_days):
        print(f"Downloading {from_date} to {to_date} ...")
        history = clean_nav_df(parse_history_text(fetch_history_text(from_date, to_date)))
        merged = attach_fund_details(history, lookup)
        inserted = save_to_db(merged)
        print(f"  rows ready: {len(merged):,}, newly inserted: {inserted:,}")
        total += inserted
        time.sleep(2)

    print(f"Done. Total inserted: {total:,}")


if __name__ == "__main__":
    backfill()