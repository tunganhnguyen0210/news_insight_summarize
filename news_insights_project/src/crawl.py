import argparse, time, hashlib, os
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from utils import load_config, ensure_dir

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; NewsInsightsBot/1.0; +https://example.com/bot)"
}

def sha1(s): return hashlib.sha1(s.encode('utf-8')).hexdigest()

def extract_links(page_url, link_selector):
    resp = requests.get(page_url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    anchors = soup.select(link_selector)
    links = []
    for a in anchors:
        href = a.get("href")
        if not href: continue
        full = urljoin(page_url, href)
        links.append(full)
    return list(dict.fromkeys(links))  # dedup, keep order

def extract_content(article_url, content_selector):
    try:
        resp = requests.get(article_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        nodes = soup.select(content_selector)
        text = " ".join([n.get_text(strip=True) for n in nodes])
        return text.strip()
    except Exception as e:
        return None

def main(cfg_path):
    cfg = load_config(cfg_path)
    raw_dir = cfg["data"]["raw_dir"]
    ensure_dir(raw_dir)
    rows = []
    for src in cfg["crawl"]["sources"]:
        name = src["name"]
        url = src["url"]
        link_selector = src["link_selector"]
        content_selector = src["content_selector"]
        max_n = cfg["project"]["max_articles_per_source"]
        print(f"[CRAWL] {name}: {url}")
        try:
            links = extract_links(url, link_selector)[:max_n]
        except Exception as e:
            print(f"  ! Failed to fetch links: {e}")
            continue
        print(f"  + Found {len(links)} links")
        for i, link in enumerate(links, 1):
            txt = extract_content(link, content_selector)
            if not txt: 
                continue
            if len(txt) < cfg["project"]["min_article_chars"]:
                continue
            rows.append({
                "id": sha1(link),
                "source": name,
                "url": link,
                "fetched_at": datetime.utcnow().isoformat(),
                "content": txt
            })
            time.sleep(0.7)  # be polite
    if not rows:
        print("No articles saved.")
        return
    df = pd.DataFrame(rows)
    out_path = os.path.join(raw_dir, f"news_raw_{int(time.time())}.csv")
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"[DONE] Saved {len(df)} articles → {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="D:\\mini_project\\news_insights_project\\config.yaml")
    args = ap.parse_args()
    main(args.config)
