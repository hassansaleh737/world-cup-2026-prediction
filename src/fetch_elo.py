import requests
import pandas as pd
import os
import re

URL = "https://eloratings.net/"


def fetch_current_elo():
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(URL, headers=headers, timeout=20)

    if response.status_code != 200:
        print("Error:", response.status_code)
        return

    html = response.text

    pattern = r'<div class="rating-item">.*?<a href="[^"]+">(.*?)</a>.*?<span class="rating-number">(.*?)</span>'
    matches = re.findall(pattern, html, re.DOTALL)

    if not matches:
        print("No ratings found. Website structure may have changed.")
        with open("data/external/elo_debug.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Saved debug HTML: data/external/elo_debug.html")
        return

    rows = []

    for team, rating in matches:
        team = re.sub("<.*?>", "", team).strip()
        rating = re.sub("[^0-9]", "", rating)

        if team and rating:
            rows.append({
                "team": team,
                "rating": int(rating)
            })

    df = pd.DataFrame(rows)

    os.makedirs("data/external", exist_ok=True)
    df.to_csv("data/external/current_elo.csv", index=False)

    print(df.head(20))
    print("Saved: data/external/current_elo.csv")


if __name__ == "__main__":
    fetch_current_elo()