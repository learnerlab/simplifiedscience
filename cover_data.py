"""
Shared data access module for the Book Cover Discovery app.
Handles loading/saving catalog, user preferences, and computing stats.
"""

import json
import os
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CATALOG_PATH = os.path.join(DATA_DIR, "covers_catalog.json")
PREFERENCES_PATH = os.path.join(DATA_DIR, "user_preferences.json")


def load_catalog():
    """Load the book cover catalog from disk."""
    if "catalog" not in st.session_state:
        if os.path.exists(CATALOG_PATH):
            with open(CATALOG_PATH, "r") as f:
                st.session_state.catalog = json.load(f)
        else:
            st.session_state.catalog = []
    return st.session_state.catalog


def load_preferences():
    """Load user swipe preferences from disk."""
    if "preferences" not in st.session_state:
        if os.path.exists(PREFERENCES_PATH):
            with open(PREFERENCES_PATH, "r") as f:
                st.session_state.preferences = json.load(f)
        else:
            st.session_state.preferences = []
    return st.session_state.preferences


def save_preference(cover_id, action):
    """Save a like/dislike preference to disk and session state."""
    prefs = load_preferences()
    entry = {
        "cover_id": cover_id,
        "action": action,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    prefs.append(entry)
    st.session_state.preferences = prefs

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(PREFERENCES_PATH, "w") as f:
        json.dump(prefs, f, indent=2)


def get_swiped_ids():
    """Get set of cover IDs that have already been swiped."""
    prefs = load_preferences()
    return {p["cover_id"] for p in prefs}


def get_unseen_covers(genre_filter=None, designer_only=False):
    """Get covers that haven't been swiped yet, with optional filters."""
    catalog = load_catalog()
    swiped = get_swiped_ids()

    unseen = [c for c in catalog if c["id"] not in swiped]

    if genre_filter:
        unseen = [
            c for c in unseen
            if any(g in c.get("categories", []) for g in genre_filter)
        ]

    if designer_only:
        unseen = [c for c in unseen if c.get("designer")]

    return unseen


def get_liked_covers():
    """Get all liked covers with full catalog info."""
    catalog = load_catalog()
    prefs = load_preferences()

    catalog_map = {c["id"]: c for c in catalog}
    liked_ids = {p["cover_id"] for p in prefs if p["action"] == "like"}

    return [catalog_map[cid] for cid in liked_ids if cid in catalog_map]


def get_all_categories():
    """Get sorted list of all unique categories in the catalog."""
    catalog = load_catalog()
    cats = set()
    for c in catalog:
        for cat in c.get("categories", []):
            cats.add(cat)
    return sorted(cats)


def get_designer_stats():
    """Get a DataFrame of designers ranked by number of likes."""
    liked = get_liked_covers()
    if not liked:
        return pd.DataFrame(columns=["designer", "design_firm", "likes", "books"])

    rows = []
    for cover in liked:
        designer = cover.get("designer", "")
        if designer:
            rows.append({
                "designer": designer,
                "design_firm": cover.get("design_firm", ""),
                "title": cover.get("title", ""),
            })

    if not rows:
        return pd.DataFrame(columns=["designer", "design_firm", "likes", "books"])

    df = pd.DataFrame(rows)
    stats = (
        df.groupby(["designer", "design_firm"])
        .agg(likes=("title", "count"), books=("title", lambda x: ", ".join(x)))
        .reset_index()
        .sort_values("likes", ascending=False)
    )
    return stats


def get_summary_stats():
    """Get summary statistics for the analytics page."""
    prefs = load_preferences()
    total = len(prefs)
    likes = sum(1 for p in prefs if p["action"] == "like")
    liked_covers = get_liked_covers()
    unique_designers = len({c["designer"] for c in liked_covers if c.get("designer")})

    return {
        "total_reviewed": total,
        "total_liked": likes,
        "like_rate": (likes / total * 100) if total > 0 else 0,
        "unique_designers": unique_designers,
    }
