import streamlit as st
from analysis import build_scores

st.set_page_config(page_title="Mutual Fund Tracker", layout="wide")
st.title("Mutual Fund Tracker")
st.caption("90-day returns for active, Direct, Growth funds, compared with their category")
st.caption("None means the category is too mixed (for example index, thematic or fund of funds) for an average to be a fair benchmark.")


@st.cache_data(ttl=3600)
def get_scores():
    return build_scores()


scores = get_scores().copy()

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
st.dataframe(scores[cols].round(2), width="stretch" ,hide_index=True)