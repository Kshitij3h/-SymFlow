#!/bin/bash
# REAL LLM Summarizer - Uses Ollama qwen2.5

INPUT_JSON="$1"
OUTPUT_JSON="$2"

echo "🤖 Summarizing with REAL LLM (Ollama qwen3:8b)..." >&2

./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import requests

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load articles
with open(input_file) as f:
    data = json.load(f)

summaries = []

for article in data['articles'][:3]:  # Limit to 3
    try:
        # Call Ollama API
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                'model': 'qwen3:8b',
                'prompt': f"Summarize this article in 2-3 sentences:\n\n{article['content'][:1000]}",
                'stream': False
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'response' in result:
                summary = result['response']
                summaries.append({
                    'url': article['url'],
                    'title': article['title'],
                    'summary': summary,
                    'original_length': article['length']
                })
                print(f"✓ Summarized: {article['title'][:40]}...", file=sys.stderr)
            else:
                print(f"✗ No response field in result: {result}", file=sys.stderr)
        else:
            print(f"✗ LLM HTTP {response.status_code} for {article['title']}: {response.text[:100]}", file=sys.stderr)
    
    except Exception as e:
        print(f"✗ Error summarizing {article['title']}: {str(e)}", file=sys.stderr)

result = {
    'success': True,
    'summaries': summaries,
    'total': len(summaries),
    'model': 'qwen3:8b'
}

with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Generated {len(summaries)} summaries with Ollama", file=sys.stderr)
PYTHON

exit $?
