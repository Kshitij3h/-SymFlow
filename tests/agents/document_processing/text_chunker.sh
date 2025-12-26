#!/bin/bash
# Text Chunker Agent - Splits text into semantic chunks

INPUT_JSON="$1"
OUTPUT_JSON="$2"

echo "✂️ Chunking text..." >&2

./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load extracted documents
with open(input_file) as f:
    data = json.load(f)

# Chunk each document (split by sentences/paragraphs)
chunks = []
chunk_id = 0

for doc in data['documents']:
    content = doc['content']
    # Split by double newlines (paragraphs) or sentences
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    
    for para in paragraphs:
        if len(para) > 50:  # Only chunk substantial paragraphs
            chunks.append({
                "chunk_id": chunk_id,
                "source": doc['filename'],
                "text": para,
                "length": len(para)
            })
            chunk_id += 1

# Save chunks
result = {
    "success": True,
    "chunks": chunks,
    "total_chunks": len(chunks)
}

with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Created {len(chunks)} text chunks", file=sys.stderr)
PYTHON

exit $?
