#!/bin/bash
# PDF Extractor Agent - Extracts text from documents

INPUT_DIR="$1"
OUTPUT_JSON="$2"

echo "📄 Extracting text from documents in $INPUT_DIR..." >&2

./venv/bin/python3 - "$INPUT_DIR" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import os

input_dir = sys.argv[1]
output_file = sys.argv[2]

# Extract text from all .txt files (simulating PDF extraction)
documents = []
for filename in sorted(os.listdir(input_dir)):
    if filename.endswith('.txt'):
        filepath = os.path.join(input_dir, filename)
        with open(filepath, 'r') as f:
            content = f.read()
        
        documents.append({
            "filename": filename,
            "content": content,
            "length": len(content)
        })

# Save extracted text
data = {
    "success": True,
    "documents": documents,
    "total_docs": len(documents)
}

with open(output_file, 'w') as f:
    json.dump(data, f, indent=2)

print(f"✓ Extracted text from {len(documents)} documents", file=sys.stderr)
PYTHON

exit $?
