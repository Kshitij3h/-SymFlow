#!/bin/bash
# Embedding Generator Agent - Generates simple embeddings

INPUT_JSON="$1"
OUTPUT_NPY="$2"

echo "🔢 Generating embeddings..." >&2

./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_NPY" <<'PYTHON'
import sys
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load chunks
with open(input_file) as f:
    data = json.load(f)

texts = [chunk['text'] for chunk in data['chunks']]

# Generate TF-IDF embeddings (simple alternative to LLM embeddings)
vectorizer = TfidfVectorizer(max_features=100)
embeddings = vectorizer.fit_transform(texts).toarray()

# Save embeddings using explicit file handle to avoid .npy auto-append
with open(output_file, 'wb') as f:
    np.save(f, embeddings)

print(f"✓ Generated embeddings: {embeddings.shape}", file=sys.stderr)
PYTHON

exit $?
