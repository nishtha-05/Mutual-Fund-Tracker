import requests
import pandas as pd
import sqlite3
from datetime import  timedelta

AMFI_URL = "https://www.amfiindia.com/spages/NAVAll.txt"
db_name = "funds.db"


def fetch_raw_nav_text():                                             # ---- DAILY JOB ----
    response = requests.get(AMFI_URL,timeout=30)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text

 
def parse_nav_text(raw_text):                                          # ---- DAILY JOB ----
    rows= []
    current_fund_house = None
    current_category = None

    for line in raw_text.split("\n"):
        line = line.strip()
        if not line:
            continue

        if ';' not in line:
            if line.startswith(("Open Ended","Close Ended","Interval Fund")):
                if "(" in  line:
                    current_category = line[line.find("(")+ 1 : line.rfind(")")]
                else:
                    current_category = line    
            else:    
                current_fund_house = line
            continue

        fields = line.split(";")
        if fields[0] == "Scheme Code":
            continue 
        if len(fields) == 8 :
            scheme_code, isin_payout, isin_reinvest, scheme_name, plan, option, nav, date = fields
            rows.append ({
                "Fund_house": current_fund_house,
                "Category_name" : current_category,
                "Scheme_code": scheme_code,
                "Scheme_name": scheme_name,
                "Plan": plan,
                "Option": option,
                "NAV": nav,
                "Date": date
            })

    df = pd.DataFrame(rows)
    return df


def fetch_history_text(from_date,to_date):                              # ---- BACKFILL ----
    url = f"https://portal.amfiindia.com/DownloadNAVHistoryReport_Po.aspx?tp=1&frmdt={from_date}&todt={to_date}"
    response = requests.get(url,timeout=60)
    response.raise_for_status()
    response.encoding="utf-8"
    return response.text


def parse_history_text(raw_text):                                    # ---- BACKFILL ----
    rows = []
    current_fund_house = None
    current_category = None

    for line in raw_text.split("\n"):
        line = line.strip()
        if not line:
            continue

        if ';' not in line:
            if line.startswith(("Open Ended", "Close Ended", "Interval Fund")):
                if "(" in line:
                    current_category = line[line.find("(") + 1 : line.rfind(")")].strip()
                else:
                    current_category = line
            else:
                current_fund_house = line
            continue

        fields = line.split(";")
        if fields[0] == "Scheme Code":
            continue
        if len(fields) == 8:
            scheme_code, scheme_name, plan, option, isin_payout, isin_reinvest, nav, date = fields
            rows.append({
                "Fund_house": current_fund_house,
                "Scheme_code": scheme_code,
                "Scheme_name": scheme_name,
                "NAV": nav,
                "Date": date,
            })
    df = pd.DataFrame(rows)
    return df    

def attach_fund_details(history_df, lookup_df):                                   # ---- BACKFILL ----
    lookup = lookup_df[["Scheme_code", "Fund_house", "Category_name", "Plan", "Option"]]
    lookup = lookup.drop_duplicates(subset="Scheme_code")
    history = history_df[["Scheme_code", "Scheme_name", "NAV", "Date"]]
    return history.merge(lookup, on="Scheme_code", how="inner")            

   



def clean_nav_df(df):                                                             # ---- DAILY JOB /Backfill----
    df = df.copy()
    df["NAV"] = pd.to_numeric(df["NAV"],errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"],format="%d-%b-%Y",errors="coerce")
    df = df.dropna(subset = ["NAV","Date"])
    return df

def init_db():                                                                   # ---- DAILY JOB ----
    conn = sqlite3.connect(db_name)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS nav_history(
            Scheme_code TEXT,
            Fund_house  TEXT,
            Category_name  TEXT,
            Scheme_name TEXT,
            Plan        TEXT,
            Option      TEXT,
            Nav         REAL,
            Date        TEXT,
            UNIQUE(Scheme_code, Date)
       
            )
""")
    conn.commit ()
    conn.close()

def save_to_db(df):                                                           # ---- DAILY JOB /Backfill ----
    df=   df.copy()
    df['Date'] = df['Date'].dt.strftime("%Y-%m-%d")
    columns = ["Scheme_code", "Fund_house", "Category_name", "Scheme_name",
               "Plan", "Option", "NAV", "Date"]
    records = df[columns].values.tolist()
    conn = sqlite3.connect(db_name)
    cursor = conn.executemany("""

        INSERT OR IGNORE INTO  nav_history
        (Scheme_code, Fund_house, Category_name, Scheme_name,
               Plan, Option, NAV, Date) VALUES
        (?,?,?,?,?,?,?,?) """ ,records)
        


    inserted = cursor.rowcount
    conn.commit()
    conn.close()
    return inserted

def load_from_db():                                                         #------ analysis and dashboard------
    conn = sqlite3.connect(db_name)
    df = pd.read_sql_query("select * from nav_history",conn)
    conn.close()
    df['Date'] =pd.to_datetime(df['Date'])
    return(df)

def make_date_ranges(end, days_back=90, chunk_days=30):
    start = end - timedelta(days=days_back - 1)
    ranges = []
    chunk_start = start
    while chunk_start <= end:
        chunk_end = min(chunk_start + timedelta(days=chunk_days - 1), end)
        ranges.append((chunk_start.strftime("%d-%b-%Y"), chunk_end.strftime("%d-%b-%Y")))
        chunk_start = chunk_end + timedelta(days=1)
    return ranges

if __name__ == "__main__":

    
    print("Fetching data from AMFI...")
    raw_text = fetch_raw_nav_text()
    df = parse_nav_text(raw_text)
    df = clean_nav_df(df)
    init_db()
    inserted = save_to_db(df)
    print(f"Inserted {inserted:,} new rows")

    # print(f"Parsed {len(df):,} raw rows")
    # print(df.head())
    # print("Before cleaning")
    # print(f"Parsed {len(df):,} raw rows")
    # print (df.dtypes)
   
    # print("After cleaning")
    # print(f"Parsed {len(df):,} raw rows")
    # print (df.dtypes)
   
    # print(f"inserted {rows_inserted :,} new rows")
