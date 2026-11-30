import pandas as pd
from fetch_data import load_from_db


def get_comparable_funds(df):
    latest = df["Date"].max()
    last_seen = df.groupby("Scheme_code")["Date"].max()
    active = last_seen[last_seen >= latest - pd.Timedelta(days=7)].index

    df = df[df["Scheme_code"].isin(active)]
    df = df[df["Plan"].str.contains("direct", case=False, na=False)]
    df = df[df["Option"].str.contains("growth", case=False, na=False)]
    return df

def calculate_returns(df, days=90):
    latest = df["Date"].max()
    start = latest - pd.Timedelta(days=days)
    window = df[df["Date"] >= start].sort_values("Date")

    result = window.groupby("Scheme_code").agg(
        Scheme_name=("Scheme_name", "last"),
        Category=("Category_name", "last"),
        first_date=("Date", "first"),
        first_nav=("Nav", "first"),
        last_nav=("Nav", "last"),
    ).reset_index()

    result = result[result["first_date"] <= start + pd.Timedelta(days=7)]
    result["Return_pct"] = (result["last_nav"] / result["first_nav"] - 1) * 100
    return result




def add_category_comparison(returns, min_funds=5, max_spread=3.0):
    returns = returns.copy()
    returns["Category"] = returns["Category"].str.replace("ELSS- Tax Saver", "ELSS", regex=False)
    returns["Category"] = returns["Category"].str.split(" - ").str[-1].str.strip().str.replace(r"\s*Fund$", "", regex=True)
    size = returns.groupby("Category")["Scheme_code"].transform("count")
    returns = returns[size >= min_funds].copy()
    returns["Category_avg"] = returns.groupby("Category")["Return_pct"].transform("mean")
    returns["Category_spread"] = returns.groupby("Category")["Return_pct"].transform("std")
    returns["Vs_category"] = returns["Return_pct"] - returns["Category_avg"]
    returns["Rank_in_category"] = returns.groupby("Category")["Return_pct"].rank(ascending=False)
    returns["Fair_comparison"] = returns["Category_spread"] <= max_spread
    return returns

def build_scores():
    df = load_from_db()
    comparable = get_comparable_funds(df)
    returns = calculate_returns(comparable)
    returns = returns.dropna(subset=["Return_pct"])
    returns = returns[~returns["Scheme_name"].str.contains(r"segregated|\bSG\s?\d", case=False, na=False)]
    return add_category_comparison(returns)

def build_history(scores, days=90):
    df = load_from_db()
    df = df[df["Scheme_code"].isin(scores["Scheme_code"])]
    start = df["Date"].max() - pd.Timedelta(days=days)
    df = df[df["Date"] >= start].sort_values("Date")
    df["Indexed"] = df["Nav"] / df.groupby("Scheme_code")["Nav"].transform("first") * 100
    cats = scores[["Scheme_code", "Category", "Fair_comparison"]]
    return df[["Scheme_code", "Date", "Indexed"]].merge(cats, on="Scheme_code")



   
if __name__ == "__main__":
    scores = build_scores()
    fair = scores[scores["Fair_comparison"]]
    cols = ["Scheme_name", "Category", "Return_pct", "Vs_category"]

    print("Funds:", len(scores), "| Categories:", scores["Category"].nunique())
    print("Funds with a fair comparison:", len(fair))
    print(fair.sort_values("Vs_category", ascending=False).head(5)[cols].to_string())
    print(fair.sort_values("Vs_category").head(5)[cols].to_string())