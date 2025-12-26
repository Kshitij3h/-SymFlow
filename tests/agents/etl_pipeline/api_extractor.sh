#!/bin/bash
# REAL API Extractor - Fetches from JSONPlaceholder API

INPUT_CONFIG="$1"
OUTPUT_JSON="$2"

echo "🌐 Extracting from REAL API (JSONPlaceholder)..." >&2

./venv/bin/python3 - "$INPUT_CONFIG" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import requests

config_file = sys.argv[1]
output_file = sys.argv[2]

# Real API calls to JSONPlaceholder
try:
    # Fetch posts
    posts_response = requests.get('https://jsonplaceholder.typicode.com/posts', timeout=10)
    posts = posts_response.json()[:100]  # Get first 100 posts
    
    # Fetch users
    users_response = requests.get('https://jsonplaceholder.typicode.com/users', timeout=10)
    users = users_response.json()
    
    # Combine data
    records = []
    for post in posts:
        user = next((u for u in users if u['id'] == post['userId']), None)
        records.append({
            'id': f"API_{post['id']:04d}",
            'title': post['title'][:50],
            'body': post['body'][:100],
            'user_name': user['name'] if user else 'Unknown',
            'user_email': user['email'] if user else 'unknown@example.com',
            'source': 'JSONPlaceholder_API'
        })
    
    data = {
        "source": "Real_API",
        "api_endpoint": "https://jsonplaceholder.typicode.com",
        "records": records,
        "total": len(records)
    }
    
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"✓ Extracted {len(records)} REAL records from JSONPlaceholder API", file=sys.stderr)

except Exception as e:
    print(f"✗ API extraction failed: {e}", file=sys.stderr)
    sys.exit(1)
PYTHON

exit $?
