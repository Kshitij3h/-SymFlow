#!/bin/bash
# REAL Article Scraper - Scrapes actual news sites

INPUT_URLS="$1"
OUTPUT_JSON="$2"

echo "📰 Scraping REAL articles from news sites..." >&2

./venv/bin/python3 - "$INPUT_URLS" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import requests
from datetime import datetime

urls_file = sys.argv[1]
output_file = sys.argv[2]

# Read URLs
with open(urls_file) as f:
    urls = [line.strip() for line in f if line.strip()]

articles = []

for url in urls[:3]:  # Limit to 3 articles
    try:
        response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        html = response.text
        
        # Simple text extraction (remove HTML tags)
        import re
        text = re.sub('<[^<]+?>', '', html)
        text = re.sub(r'\s+', ' ', text).strip()
        
        articles.append({
            'url': url,
            'title': url.split('/')[-1] if url.split('/')[-1] else 'Article',
            'content': text[:2000],  # First 2000 chars
            'scraped_at': datetime.now().isoformat(),
            'length': len(text)
        })
        
        print(f"✓ Scraped {url[:50]}... ({len(text)} chars)", file=sys.stderr)
    
    except Exception as e:
        print(f"✗ Failed to scrape {url}: {e}", file=sys.stderr)

data = {
    'success': True,
    'articles': articles,
    'total': len(articles)
}

with open(output_file, 'w') as f:
    json.dump(data, f, indent=2)

print(f"✓ Scraped {len(articles)} real articles", file=sys.stderr)
PYTHON

exit $?
