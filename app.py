import altair as alt
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Mutual Fund Tracker", layout="wide")
st.title("Mutual Fund Tracker")
st.caption("90-day returns for active, Direct, Growth funds, compared with their category")
st.caption("None means the category is too mixed (for example index, thematic or fund of funds) for an average to be a fair benchmark.")



@st.cache_data(ttl=3600)
def get_scores():
    return pd.read_csv("scores.csv", dtype={"Scheme_code": str})


@st.cache_data(ttl=3600)
def get_history():
    history = pd.read_csv("history.csv", dtype={"Scheme_code": str}, parse_dates=["Date"])
    details = get_scores()[["Scheme_code", "Category", "Fair_comparison"]]
    return history.merge(details, on="Scheme_code")


all_scores = get_scores().copy()
st.caption(f"Data as of {all_scores['As_of'].iloc[0]}")

# ---- Summary numbers ----
c1, c2, c3 = st.columns(3)
c1.metric("Funds analysed", f"{len(all_scores):,}")
c2.metric("Funds with a fair comparison", f"{int(all_scores['Fair_comparison'].sum()):,}")
c3.metric("Categories", all_scores["Category"].nunique())

# ---- Chart 1: average return by category ----
st.subheader("Which categories did best over 90 days?")
by_cat = (all_scores[all_scores["Fair_comparison"]]
          .groupby("Category")
          .agg(Avg_return=("Return_pct", "mean"), Funds=("Scheme_code", "count"))
          .reset_index())
chart = alt.Chart(by_cat).mark_bar().encode(
    x=alt.X("Avg_return:Q", title="Average 90-day return (%)"),
    y=alt.Y("Category:N", sort="-x", title=None, axis=alt.Axis(labelLimit=300)),
    color=alt.condition(alt.datum.Avg_return > 0, alt.value("#2e7d32"), alt.value("#c62828")),
    tooltip=["Category", "Funds", alt.Tooltip("Avg_return:Q", format=".2f")],
).properties(height=max(200, 22 * len(by_cat)))
st.altair_chart(chart, width="stretch")



# ---- Chart 2: how mixed is each category? ----
MAX_SPREAD = 3.0
st.subheader("Why can't some categories be compared fairly?")
st.caption("Spread = how far apart the funds in a category are (the standard deviation of their 90-day returns). Above the limit of 3.0, the category average is not a fair benchmark.")
spread = (all_scores.groupby("Category")
          .agg(Spread=("Category_spread", "first"), Funds=("Scheme_code", "count"))
          .reset_index())
bars = alt.Chart(spread).mark_bar().encode(
    x=alt.X("Spread:Q", title="Spread of 90-day returns (percentage points)"),
    y=alt.Y("Category:N", sort="-x", title=None, axis=alt.Axis(labelLimit=300)),
    color=alt.condition(alt.datum.Spread > MAX_SPREAD, alt.value("#c62828"), alt.value("#2e7d32")),
    tooltip=["Category", "Funds", alt.Tooltip("Spread:Q", format=".2f")],
)
limit = alt.Chart(pd.DataFrame({"x": [MAX_SPREAD]})).mark_rule(strokeDash=[6, 4], color="#aaaaaa").encode(x="x:Q")
st.altair_chart((bars + limit).properties(height=max(200, 22 * len(spread))), width="stretch")



# ---- Line chart: one fund over 90 days ----
st.subheader("How has a fund moved over the last 90 days?")
all_scores["Label"] = all_scores["Scheme_name"] + " (" + all_scores["Scheme_code"] + ")"
pick = st.selectbox("Pick a fund", sorted(all_scores["Label"]))
fund = all_scores[all_scores["Label"] == pick].iloc[0]

history = get_history()
fund_line = history[history["Scheme_code"] == fund["Scheme_code"]][["Date", "Indexed"]].assign(Series="This fund")
lines = [fund_line]
if fund["Fair_comparison"]:
    cat_line = (history[history["Category"] == fund["Category"]]
                .groupby("Date")["Indexed"].mean().reset_index()
                .assign(Series="Category average"))
    lines.append(cat_line)
else:
    st.caption("This fund's category is too mixed for an average to be a fair benchmark, so only the fund is shown.")

line_chart = alt.Chart(pd.concat(lines)).mark_line().encode(
    x=alt.X("Date:T", title=None),
    y=alt.Y("Indexed:Q", scale=alt.Scale(zero=False), title="Value of 100 invested 90 days ago"),
    color=alt.Color("Series:N", title=None),
    tooltip=["Series", alt.Tooltip("Date:T"), alt.Tooltip("Indexed:Q", format=".2f")],
).properties(height=350)
st.altair_chart(line_chart, width="stretch")


# ---- Table ----
st.subheader("All funds")
scores = all_scores.copy()

# Only show category comparisons where the category is a fair benchmark
scores.loc[~scores["Fair_comparison"], ["Category_avg", "Vs_category", "Rank_in_category"]] = None
fair_only = st.checkbox("Only funds with a fair category comparison", value=True)
if fair_only:
    scores = scores[scores["Fair_comparison"]]

categories = ["All"] + sorted(scores["Category"].unique())
choice = st.selectbox("Category", categories)
if choice != "All":
    scores = scores[scores["Category"] == choice]

scores = scores.sort_values("Return_pct", ascending=False)

cols = ["Scheme_name", "Category", "Return_pct", "Category_avg",
        "Vs_category", "Rank_in_category", "Fair_comparison"]

st.write(f"{len(scores):,} funds shown")
st.dataframe(scores[cols].round(2), width="stretch", hide_index=True)