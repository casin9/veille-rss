import feedparser
import json
import os
from datetime import datetime, timezone

with open("feeds.txt", "r", encoding="utf-8") as f:
    urls = [line.strip() for line in f if line.strip()]

articles = []

if os.path.exists("articles.json"):
    with open("articles.json", "r", encoding="utf-8") as f:
        articles = json.load(f)

liens_connus = {article["link"] for article in articles}

for url in urls:
    flux = feedparser.parse(url)

    for entry in flux.entries:
        lien = entry.get("link", "")

        if lien and lien not in liens_connus:
            articles.append({
                "title": entry.get("title", ""),
                "link": lien,
                "source": flux.feed.get("title", url),
                "published": entry.get("published", ""),
                "collected": datetime.now(timezone.utc).isoformat()
            })
            liens_connus.add(lien)

with open("articles.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)
