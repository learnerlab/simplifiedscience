import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cover_data import (
    load_catalog,
    get_unseen_covers,
    get_all_categories,
    save_preference,
    load_preferences,
)

st.set_page_config(page_title="Book Cover Discovery", page_icon="📚", layout="centered")

st.title("Book Cover Discovery")
st.caption("Swipe through great book covers — like the ones that inspire you.")

# Check if catalog exists
catalog = load_catalog()
if not catalog:
    st.error(
        "No book covers found. Run `python collect_covers.py` first to populate the catalog."
    )
    st.stop()

# --- Sidebar filters ---
st.sidebar.header("Filters")

all_categories = get_all_categories()
genre_filter = st.sidebar.multiselect("Genre", all_categories) if all_categories else []
designer_only = st.sidebar.checkbox("Only show covers with designer info")

prefs = load_preferences()
st.sidebar.markdown("---")
st.sidebar.metric("Total in catalog", len(catalog))
st.sidebar.metric("Already reviewed", len(prefs))

# --- Get unseen covers ---
unseen = get_unseen_covers(
    genre_filter=genre_filter if genre_filter else None,
    designer_only=designer_only,
)

if not unseen:
    st.success("You've reviewed all the covers!")
    st.balloons()
    st.info("Head over to **Cover Analytics** to see your patterns and top designers.")
    if st.button("Reset all preferences"):
        if os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "user_preferences.json")):
            os.remove(os.path.join(os.path.dirname(__file__), "..", "data", "user_preferences.json"))
        for key in ["preferences", "current_index"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    st.stop()

# Track position
if "current_index" not in st.session_state:
    st.session_state.current_index = 0

idx = st.session_state.current_index % len(unseen)
cover = unseen[idx]

st.sidebar.metric("Remaining", len(unseen))

# --- Cover card ---
st.markdown("---")

# Display cover image
col_img = st.columns([1, 2, 1])
with col_img[1]:
    st.image(cover["cover_url"], width=350, use_container_width=False)

# Metadata
st.subheader(cover["title"])
st.markdown(f"**Author:** {', '.join(cover.get('authors', ['Unknown']))}")

if cover.get("designer"):
    st.markdown(f"**Designer:** {cover['designer']}")
    if cover.get("design_firm"):
        st.markdown(f"**Firm:** {cover['design_firm']}")
else:
    st.markdown("**Designer:** Unknown")

if cover.get("categories"):
    st.markdown(f"**Genre:** {', '.join(cover['categories'])}")

if cover.get("publisher"):
    st.caption(f"Publisher: {cover['publisher']}")

# --- Like / Dislike buttons ---
st.markdown("")
col1, col2 = st.columns(2)

with col1:
    if st.button("👎 Pass", use_container_width=True, type="secondary"):
        save_preference(cover["id"], "dislike")
        st.session_state.current_index += 1
        st.rerun()

with col2:
    if st.button("❤️ Like", use_container_width=True, type="primary"):
        save_preference(cover["id"], "like")
        st.session_state.current_index += 1
        st.rerun()

# Skip button
st.markdown("")
if st.button("Skip (see later)", use_container_width=True):
    st.session_state.current_index += 1
    st.rerun()
