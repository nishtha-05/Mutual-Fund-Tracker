from fetch_data import load_from_db
from analysis import build_scores, build_history

latest = load_from_db()["Date"].max()
scores = build_scores()
scores["As_of"] = latest.strftime("%Y-%m-%d")
scores.to_csv("scores.csv", index=False)

history = build_history(scores)[["Scheme_code", "Date", "Indexed"]]
history["Indexed"] = history["Indexed"].round(3)
history.to_csv("history.csv", index=False)

print(f"Saved {len(scores):,} funds to scores.csv (data as of {scores['As_of'].iloc[0]})")
print(f"Saved {len(history):,} rows to history.csv")