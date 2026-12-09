import pandas as pd
import json
from googleapiclient.discovery import build
from pathlib import Path

API_KEY = 'get_your_own_key'    

youtube = build('youtube', 'v3', developerKey=API_KEY)

request = youtube.search().list(
    part="snippet",
    q="Archery", # Key word to search videos/shorts
    type="video",
    maxResults=50
)
response = request.execute()    

comment_response = youtube.commentThreads().list(
    part="snippet",
    videoId=video_id,
    maxResults=100,
    order="time",
    textFormat="plainText",
).execute()

data_path = Path(__file__).resolve().parent / "youtube_archery.json"

with data_path.open("w", encoding="utf-8") as file:
    json.dump(response, file, ensure_ascii=False, indent=2)

data_path2 = Path(__file__).resolve().parent / "comments.json"

with data_path2.open("w", encoding="utf-8") as file:
    json.dump(comment_response, file, ensure_ascii=False, indent=2)

print(f"Saved response to {data_path}")