"""Explore a saved YouTube Data API search response."""
import json
from html import unescape
from pathlib import Path

import pandas as pd
import streamlit as st

DEFAULT_FILE = Path(__file__).with_name("youtube_archery.json")
VIDEO_COLUMNS = ["video_id", "title", "channel", "published_at"]


def parse_videos(data):
    """Extract one row per video from a search.list response."""
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("Expected a YouTube search response with an 'items' list.")

    rows = []
    for item in data["items"]:
        if not isinstance(item, dict):
            raise ValueError("Each search result must be a JSON object.")
        video_id = (item.get("id") or {}).get("videoId")
        if not video_id:
            continue
        snippet = item.get("snippet") or {}
        rows.append({
            "video_id": video_id,
            "title": unescape(snippet.get("title") or ""),
            "channel": unescape(snippet.get("channelTitle") or ""),
            "published_at": snippet.get("publishedAt"),
        })

    videos = pd.DataFrame(rows, columns=VIDEO_COLUMNS).drop_duplicates("video_id")
    videos["published_at"] = pd.to_datetime(
        videos["published_at"], errors="coerce", utc=True
    )
    return videos

def main():
    st.set_page_config(page_title="YouTube Search Dashboard", layout="wide")
    st.title("YouTube Search Dashboard")
    st.caption("Explore the videos in your saved search results.")

    uploaded = st.sidebar.file_uploader("YouTube search response", type="json")
    if uploaded is None and not DEFAULT_FILE.is_file():
        st.info("Upload your search response JSON or place youtube_archery.json beside this script.")
        return

    try:
        raw = uploaded.getvalue() if uploaded is not None else DEFAULT_FILE.read_bytes()
        videos = parse_videos(json.loads(raw))
    except (OSError, ValueError, AttributeError, TypeError) as error:
        st.error(f"Could not read the search response. {error}")
        return

    if videos.empty:
        st.info("This file contains no video results.")
        return

    keyword = st.sidebar.text_input("Search video titles").strip()
    channels = st.sidebar.multiselect(
        "Channels", sorted(channel for channel in videos["channel"].unique() if channel)
    )
    filtered = videos[videos["title"].str.contains(keyword, case=False, regex=False)]
    if channels:
        filtered = filtered[filtered["channel"].isin(channels)]

    video_metric, channel_metric = st.columns(2)
    video_metric.metric("Videos shown", f"{len(filtered)} / {len(videos)}")
    channel_metric.metric("Channels shown", filtered["channel"].replace("", pd.NA).nunique())

    if filtered.empty:
        st.info("No videos match your filters.")
        return
    chart, channel_chart = st.columns(2)
    published = filtered["published_at"].dropna()
    with chart:
        st.subheader("Uploads by month")
        if published.empty:
            st.caption("No valid publication dates in this selection.")
        else:
            monthly = published.dt.strftime("%Y-%m").value_counts().sort_index()
            st.bar_chart(monthly.rename("Videos"))
    with channel_chart:
        st.subheader("Channels with the most results")
        counts = filtered.loc[filtered["channel"].ne(""), "channel"].value_counts().head(10)
        if counts.empty:
            st.caption("No channel names in this selection.")
        else:
            st.bar_chart(counts.rename("Videos"), horizontal=True, sort="-Videos")

    st.subheader("Videos")
    table = filtered.sort_values("published_at", ascending=False).copy()
    table["watch_url"] = "https://www.youtube.com/watch?v=" + table["video_id"]
    st.dataframe(
        table[["title", "channel", "published_at", "watch_url"]],
        hide_index=True,
        column_config={
            "title": "Title",
            "channel": "Channel",
            "published_at": st.column_config.DatetimeColumn("Published (UTC)", format="YYYY-MM-DD"),
            "watch_url": st.column_config.LinkColumn("YouTube", display_text="Watch"),
        },
    )
    st.download_button(
        "Download filtered CSV",
        table.to_csv(index=False).encode("utf-8-sig"),
        file_name="youtube_videos_filtered.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()

# py -m streamlit.web.cli run Streamlit_Dashboard.py