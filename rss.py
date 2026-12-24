import json
import os
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import feedparser

NOW = datetime.now(timezone.utc)
CUTOFF = NOW - timedelta(hours=24)


def publication_date(value):
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        try:
            dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        except (TypeError, ValueError):
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def recent(article):
    dt = publication_date(article.get('published', ''))
    return dt is not None and CUTOFF <= dt <= NOW


with open('feeds.txt', encoding='utf-8') as f:
    urls = [line.strip() for line in f if line.strip() and not line.lstrip().startswith('#')]

articles = []
if os.path.exists('articles.json'):
    with open('articles.json', encoding='utf-8') as f:
        previous = json.load(f)
    if isinstance(previous, list):
        articles = [a for a in previous if isinstance(a, dict) and recent(a)]

known = {a.get('link') for a in articles if a.get('link')}

for url in urls:
    try:
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            print(f'Flux illisible : {url} : {feed.bozo_exception}')
        for entry in feed.entries:
            link = entry.get('link', '')
            if not link or link in known:
                continue
            article = {
                'title': entry.get('title', ''),
                'link': link,
                'source': feed.feed.get('title', url),
                'published': entry.get('published', entry.get('updated', '')),
                'collected': NOW.isoformat(),
            }
            if recent(article):
                articles.append(article)
                known.add(link)
    except Exception as exc:
        print(f'Erreur pour {url}: {exc}')

articles.sort(key=lambda a: publication_date(a['published']), reverse=True)
with open('articles.json', 'w', encoding='utf-8') as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)
print(f'{len(articles)} articles des dernières 24 heures conservés')
