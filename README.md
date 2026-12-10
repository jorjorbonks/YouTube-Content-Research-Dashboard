# Test-Repo
YouTube Content Research Dashboard
==================================

Explore a sample of public YouTube videos for a search term such as
"Archery". The project uses Python to collect video metadata and Streamlit
to compare publishing activity, views, and engagement across the results.

Project files
-------------

Extract_Data.py            Collects search results and video details.
Streamlit_Dashboard.py     Loads the saved data and displays the dashboard.
youtube_archery.json       Generated data snapshot for the default query.

If your dashboard script is named youtube_dashboard.py, use that filename
in the launch command below.

1. Set up Python
----------------

Open PowerShell in the project folder and run:

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install google-api-python-client streamlit pandas altair isodate

Use the same Python executable for installation, extraction, and dashboard
commands. If you use VS Code's Run button, select the project's .venv
interpreter. If you already have a working Python environment, you can use
its executable in place of .\.venv\Scripts\python.exe.

2. Collect a dataset
--------------------

Create or select a Google Cloud project, enable YouTube Data API v3, and
create an API key. Keep the real key out of source code and GitHub.

To read the key from the environment, use these lines in Extract_Data.py
in place of a hardcoded API_KEY value:

    import os
    API_KEY = os.environ["get_your_own_key"]

Set the key in the same PowerShell window and then run the extractor:

    $env:get_your_own_key = '<your YouTube API key>'
    .\.venv\Scripts\python.exe Extract_Data.py

Change the q argument in Extract_Data.py to research another topic.
The current search setup requests up to 50 results on its first page.
The extractor uses each result's video ID to fetch duration, views,
likes, and comment counts, then saves the combined response as JSON.
The comment count measures discussion volume. Reading the comments
themselves requires a separate API request.

3. Open the dashboard
---------------------

    .\.venv\Scripts\python.exe -m streamlit run Streamlit_Dashboard.py

Open the local URL printed in the terminal. Place youtube_archery.json
beside the dashboard script to load it automatically, or upload a
compatible JSON file from the sidebar. If you already have a snapshot,
you can launch the dashboard without an API key or another API request.

Dashboard features
------------------

- Search video titles and select channels. Set minimum views, likes,
  comments, or duration in seconds. A minimum of zero disables that filter.
- Compare monthly upload counts with the average lifetime views per day
  for the videos published each month. Each video with a view count
  contributes one views-per-day value to its month's average.
- See the channels most represented in the filtered results.
- Use the progress bar to see what share of known views in the loaded
  dataset comes from the filtered selection.
- Review titles, publication dates, duration, views, likes, and comment
  counts in the table. Open individual videos or download the filtered CSV.

Interpreting the results
------------------------

The charts describe the videos returned by your search. The monthly
line groups videos by publication month and uses their lifetime view
counts. To measure views gained during a specific week or month, collect
dated snapshots and compare the change in views for the same video IDs.
Use the snapshot date when calculating video age for views per day.
Missing counts are excluded from the corresponding average and from
results with a positive minimum for that metric.

Troubleshooting
---------------

- ModuleNotFoundError: Run the install command and the failing script
  with the same Python executable. For googleapiclient, install
  google-api-python-client.
- Empty statistics: Regenerate the JSON after adding the video-details
  request. A search-only response contains titles and other basic metadata.
- JSON file missing: Run the extractor or upload an existing snapshot.
- No videos match: Clear the title and channel filters or lower the
  minimum thresholds.
