import pandas as pd
import json
from googleapiclient.discovery import build
from pathlib import Path

API_KEY = 'get_your_own_key'    

youtube = build('youtube', 'v3', developerKey=API_KEY)

response = youtube.search().list(
    part="snippet",
    q="Archery", # Key word to search videos/shorts
    type="video",
    maxResults=50
).execute()

video_ids = [item["id"]["videoId"] for item in response["items"]]

if video_ids:
    details = youtube.videos().list(
        part="contentDetails,statistics",
        id=",".join(video_ids),
    ).execute()

    details_by_id = {video["id"]: video for video in details["items"]}

    for item in response["items"]:
        video = details_by_id.get(item["id"]["videoId"], {})
        item["contentDetails"] = video.get("contentDetails", {})
        item["statistics"] = video.get("statistics", {})


data_path = Path(__file__).resolve().parent / "youtube_archery.json"

with data_path.open("w", encoding="utf-8") as file:
    json.dump(response, file, ensure_ascii=False, indent=2)

print(f"Saved response to {data_path}")