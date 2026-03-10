import streamlit as st
import altair as alt
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cover_data import (
    get_summary_stats,
    get_liked_covers,
    get_designer_stats,
    load_preferences,
)

st.set_page_config(page_title="Cover Analytics", page_icon="📊", layout="wide")

st.title("Cover Analytics")
st.caption("Patterns in your liked covers, top designers, and outreach candidates.")

prefs = load_preferences()
if not prefs:
    st.info("No swipe data yet. Go to **Book Covers** and start swiping!")
    st.stop()

# --- Summary metrics ---
stats = get_summary_stats()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Reviewed", stats["total_reviewed"])
col2.metric("Total Liked", stats["total_liked"])
col3.metric("Like Rate", f"{stats['like_rate']:.0f}%")
col4.metric("Unique Designers", stats["unique_designers"])

st.markdown("---")

# --- Top Designers ---
designer_stats = get_designer_stats()

if not designer_stats.empty:
    st.subheader("Top Designers")

    # Flag outreach candidates
    designer_stats["outreach"] = designer_stats["likes"].apply(
        lambda x: "Yes" if x >= 3 else ""
    )

    chart = (
        alt.Chart(designer_stats.head(15))
        .mark_bar()
        .encode(
            x=alt.X("likes:Q", title="Number of Likes"),
            y=alt.Y("designer:N", sort="-x", title="Designer"),
            color=alt.condition(
                alt.datum.likes >= 3,
                alt.value("#ff4b4b"),
                alt.value("#4b8bff"),
            ),
            tooltip=["designer", "design_firm", "likes", "books"],
        )
        .properties(height=400)
    )
    st.altair_chart(chart, use_container_width=True)

    st.caption("Red bars = outreach candidates (3+ likes)")

    # Designer detail table
    st.subheader("Designer Details")
    display_df = designer_stats[["designer", "design_firm", "likes", "books", "outreach"]].copy()
    display_df.columns = ["Designer", "Firm", "Likes", "Books", "Outreach Candidate"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)
else:
    st.info("No designer data in your liked covers yet.")

st.markdown("---")

# --- Genre Breakdown ---
liked = get_liked_covers()

if liked:
    st.subheader("Genre Breakdown")

    genre_rows = []
    for cover in liked:
        for cat in cover.get("categories", []):
            genre_rows.append({"genre": cat})

    if genre_rows:
        genre_df = pd.DataFrame(genre_rows)
        genre_counts = genre_df["genre"].value_counts().reset_index()
        genre_counts.columns = ["genre", "count"]

        genre_chart = (
            alt.Chart(genre_counts.head(10))
            .mark_bar()
            .encode(
                x=alt.X("count:Q", title="Liked Covers"),
                y=alt.Y("genre:N", sort="-x", title="Genre"),
                color=alt.value("#4b8bff"),
                tooltip=["genre", "count"],
            )
            .properties(height=300)
        )
        st.altair_chart(genre_chart, use_container_width=True)
    else:
        st.caption("No genre data available for liked covers.")

    st.markdown("---")

    # --- Liked Covers Gallery ---
    st.subheader("Your Liked Covers")

    cols_per_row = 3
    for i in range(0, len(liked), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, col in enumerate(cols):
            if i + j < len(liked):
                cover = liked[i + j]
                with col:
                    st.image(cover["cover_url"], width=200, use_container_width=False)
                    st.markdown(f"**{cover['title']}**")
                    if cover.get("designer"):
                        st.caption(f"Designer: {cover['designer']}")
                    st.caption(f"By {', '.join(cover.get('authors', ['Unknown']))}")
