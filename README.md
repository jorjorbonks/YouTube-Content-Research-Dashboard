# Test-Repo
YouTube Content Research Dashboard
==================================

Explore a sample of public YouTube videos for a search term such as
"Archery". This 95% vibe coded project uses Python to collect video metadata and Streamlit
to compare publishing activity, views, and engagement across the results.

Project files
-------------

Extract_Data.py            Collects search results and video details.
Streamlit_Dashboard.py     Loads the saved data and displays the dashboard.
youtube_archery.json       Generated data snapshot for the example query.



1. Install all the python libraries
----------------

pandas
json
googleapiclient.discovery
pathlib
html
isodate
streamlit
altair

2. Collect a dataset
--------------------

a) Create or select a Google Cloud project, enable YouTube Data API v3, and
create a FREE API key. DO NOT SHARE your API key publicly. 

b) Open Extract_Data.py and change line 6 with your own API key

API_KEY = 'get_your_own_key' 

c) In line 12, replace "Archery" with the search word(s) you want to explore
(e.g. "Travel blogs", "Fencing", "Minecraft")

q="Archery", # Key word to search videos/shorts

d) The current setup only produces the top 50 videos from your search word(s).
Change the number in line 14 to your desired value.
Preferably in multiples of 50 to maximise quota usage.

maxResults=50

NOTE!!! The free youtube API key has a daily quota limit. 
You can extract an estimated maximum 5,000 videos a day.

3. Open the dashboard
---------------------

How I do it (Not the most efficient)
Open Streamlit_Dashboard.py with an IDE(VS Code)

In the terminal, run the line below
py -m streamlit.web.cli run Streamlit_Dashboard.py



Dashboard features
------------------

- Search video titles and select channels. Set minimum views/likes. A minimum of zero disables that filter.

- Compare monthly upload counts with the average lifetime views per day
  for the videos published each month. 
  
- See the channels most represented in the filtered results.

- See what share of known views in the loaded
  dataset comes from the filtered selection.

- Review titles, publication dates, duration, views, likes, and comment
  counts in the table. Open individual videos or download the filtered CSV.

![Overview 1](screenshots/Dashboard_overview1.png)

![Overview 2](screenshots/Dashboard_overview2.png)


