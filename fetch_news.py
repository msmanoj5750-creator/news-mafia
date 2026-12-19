import json
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen
from datetime import datetime, timezone

FEEDS = {
    "Italy": "https://www.ansa.it/sito/notizie/topnews/topnews_rss.xml",
    "World": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "Tech & Business": "https://feeds.bbci.co.uk/news/business/rss.xml",
    "Travel": "https://www.theguardian.com/travel/rss",
}

MAX_ITEMS_PER_CATEGORY = 6

def fetch_feed(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (NewsMafiaBot/1.0)"})
    with urlopen(req, timeout=15) as response:
        data = response.read()
    root = ET.fromstring(data)
    items = []
    for item in root.findall(".//item")[:MAX_ITEMS_PER_CATEGORY]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc = (item.findtext("description") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        if title and link:
            items.append({
                "title": title,
                "link": link,
                "summary": desc[:220] + ("..." if len(desc) > 220 else ""),
                "pubDate": pub_date,
            })
    return items

def main():
    output = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "categories": {}
    }
    for category, url in FEEDS.items():
        try:
            output["categories"][category] = fetch_feed(url)
        except Exception as e:
            print(f"Error fetching {category}: {e}")
            output["categories"][category] = []

    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
