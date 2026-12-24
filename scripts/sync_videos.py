"""Sync videos-data.json with the YouTube channel (public videos only).
Updates titles, adds new videos, never removes anything."""
import json, os, urllib.parse, urllib.request

KEY = os.environ["YOUTUBE_API_KEY"]
CHANNEL = "UCsDXGZZDQsxJ65LA-ow7pJg"
UPLOADS = "UU" + CHANNEL[2:]
API = "https://www.googleapis.com/youtube/v3/playlistItems"

def page(token=None):
    q = {"part": "snippet,contentDetails", "playlistId": UPLOADS, "maxResults": 50, "key": KEY}
    if token:
        q["pageToken"] = token
    with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(q), timeout=60) as r:
        return json.load(r)

yt, token = {}, None
while True:
    data = page(token)
    for it in data.get("items", []):
        sn, cd = it["snippet"], it["contentDetails"]
        if sn["title"] in ("Private video", "Deleted video"):
            continue
        vid = cd["videoId"]
        date = cd.get("videoPublishedAt") or sn["publishedAt"]
        yt["https://www.youtube.com/watch?v=" + vid] = (sn["title"], date)
    token = data.get("nextPageToken")
    if not token:
        break

assert len(yt) > 4000, f"only {len(yt)} videos fetched, refusing to write"

d = json.load(open("videos-data.json", encoding="utf-8"))
changed = added = 0
for x in d:
    if x["url"] in yt and x["title"] != yt[x["url"]][0]:
        x["title"] = yt[x["url"]][0]
        changed += 1
have = {x["url"] for x in d}
for u, (t, dt) in yt.items():
    if u not in have:
        d.append({"title": t, "url": u, "date": dt})
        added += 1
d.sort(key=lambda x: x["date"])
with open("videos-data.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
print(f"fetched={len(yt)} retitled={changed} added={added} total={len(d)}")
