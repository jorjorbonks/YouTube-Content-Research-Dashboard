import json
from html import unescape
from pathlib import Path
import isodate
import pandas as pd
import streamlit as st
import altair as alt

DEFAULT_FILE = Path(__file__).with_name("youtube_archery.json")
VIDEO_COLUMNS = ["video_id", "title", "channel", "published_at", "duration",
                 "views", "likes", "comments"]

def get_seconds(duration):
    return isodate.parse_duration(duration).total_seconds()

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
        stat = item.get("statistics") or {}
        content = item.get("contentDetails") or {}
        duration = content.get("duration")
        rows.append({
            "video_id": video_id,
            "title": unescape(snippet.get("title") or ""),
            "channel": unescape(snippet.get("channelTitle") or ""),
            "published_at": snippet.get("publishedAt"),
            "duration": int(get_seconds(duration)) if duration else None,
            "views": stat.get("viewCount"),
            "likes": stat.get("likeCount"),
            "comments": stat.get("commentCount"),
        })

    videos = pd.DataFrame(rows, columns=VIDEO_COLUMNS).drop_duplicates("video_id")
    videos["published_at"] = pd.to_datetime(
        videos["published_at"], errors="coerce", utc=True
    )
    videos["views"] = videos["views"].fillna(0).astype('int64')
    videos["likes"] = videos["likes"].fillna(0).astype('int64')
    videos["comments"] = videos["comments"].fillna(0).astype('int64')
    return videos

def main():
    st.set_page_config(page_title="YouTube Search Dashboard", layout="wide")
    st.title("YouTube Search Dashboard")
    st.caption("Explore the videos in your saved search results.")
    st.sidebar.subheader("Manual upload of youtube API data (json file)")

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

    st.sidebar.subheader("Filter Selections")
    keyword = st.sidebar.text_input("Search video titles").strip()
    channels = st.sidebar.multiselect(
        "Channels", sorted(channel for channel in videos["channel"].unique() if channel)
    )
    min_views = st.sidebar.number_input("Minimum views", min_value=0, value=0, step=1_000)
    min_likes = st.sidebar.number_input("Minimum likes", min_value=0, value=0, step=1)


    mask = videos["title"].str.contains(keyword, case=False, regex=False, na=False)

    if channels:
        mask &= videos["channel"].isin(channels)

    for column, minimum in {
        "views": min_views,
        "likes": min_likes,
    }.items():
        if minimum > 0:
            mask &= videos[column].ge(minimum).fillna(False)

    total_views = videos["views"].sum(min_count=1)
    filtered = videos.loc[mask]
    filtered_views = filtered["views"].sum()

    video_metric, channel_metric = st.columns(2)
    video_metric.metric("Videos shown", f"{len(filtered)} / {len(videos)}")
    channel_metric.metric("Channels shown", filtered["channel"].replace("", pd.NA).nunique())

    if filtered.empty:
        st.info("No videos match your filters.")
        return
    chart = st.container()
    published = filtered["published_at"].dropna()
    
    with chart:
        st.subheader("Uploads and views per day by month")
        chart_data = filtered.dropna(subset=["published_at"]).copy()

        if chart_data.empty:
            st.caption("No valid publication dates in this selection.")
        else:
            chart_data["upload_month"] = chart_data["published_at"].dt.strftime("%Y-%m")

            # Use the date the view counts were collected, if you saved it.
            snapshot_at = pd.Timestamp.now(tz="UTC")
            age_days = (
                (snapshot_at - chart_data["published_at"])
                .dt.total_seconds()
                .div(86_400)
            )
            chart_data["views_per_day"] = (
                chart_data["views"]
                .div(age_days.clip(lower=1))
                .where(age_days.ge(0))
            )

            monthly = (
                chart_data.groupby("upload_month", as_index=False)
                .agg(
                    uploads=("video_id", "size"),
                    avg_views_per_day=("views_per_day", "mean"),
                    videos_with_views=("views_per_day", "count"),
                )
            )

            base = alt.Chart(monthly).encode(
                x=alt.X("upload_month:O", title="Upload month", sort="ascending"),
            )

            bars = base.mark_bar(color="#2477CF").encode(
                y=alt.Y("uploads:Q", title="Uploads", axis=alt.Axis(orient="left")),
                tooltip=[
                    alt.Tooltip("upload_month:O", title="Upload month"),
                    alt.Tooltip("uploads:Q", title="Uploads"),
                ],
            )

            line = base.mark_line(color="#F5B300", 
                                  point=alt.OverlayMarkDef(color="#BF1919", filled=True, size=65)).encode(
                y=alt.Y(
                    "avg_views_per_day:Q",
                    title="Avg. views per day per video",
                    axis=alt.Axis(orient="right", titleColor="#F5B300"),
                ),
                tooltip=[
                    alt.Tooltip("upload_month:O", title="Upload month"),
                    alt.Tooltip("avg_views_per_day:Q", title="Avg. views/day", format=",.1f"),
                    alt.Tooltip("videos_with_views:Q", title="Videos in average"),
                ],
            )

            st.altair_chart(alt.layer(bars, line).resolve_scale(y="independent"))
    
    channel_chart, prop_view_chart = st.columns(2)
    
    with channel_chart:
        st.subheader("Channels with the most results")
        counts = filtered.loc[filtered["channel"].ne(""), "channel"].value_counts().head(10)
        if counts.empty:
            st.caption("No channel names in this selection.")
        else:
            st.bar_chart(counts.rename("Videos"), horizontal=True, sort="-Videos")
    
    with prop_view_chart:
        st.subheader("Share of dataset views")

        if pd.notna(total_views) and total_views > 0:
            view_share = float(filtered_views / total_views)

            st.markdown(f"### {view_share:.1%}")
            st.progress(view_share)
            st.caption(f"{filtered_views:,} of {total_views:,} views in the dataset")
        else:
            st.caption("View share is unavailable for this dataset.")

    st.subheader("Videos")
    table = filtered.sort_values("published_at", ascending=False).copy()
    table["watch_url"] = "https://www.youtube.com/watch?v=" + table["video_id"]
    st.dataframe(
        table[["title", "channel", "published_at", "watch_url", "duration",
                 "views", "likes", "comments"]].style.format
                 (
                     {"views": "{:,d}", "likes": "{:,d}", "comments": "{:,d}",
                      }, na_rep="—",),
        hide_index=True,
        column_config={
            "title": "Title",
            "channel": "Channel",
            "published_at": st.column_config.DatetimeColumn("Published (UTC)", format="YYYY-MM-DD"),
            "watch_url": st.column_config.LinkColumn("YouTube", display_text="Watch"),
            "duration": "Duration",
            "views": "Views",
            "likes": "Likes",
            "comments": "Comments",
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