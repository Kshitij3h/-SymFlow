#!/bin/bash
# Query Engine Agent - Queries the vector database

INPUT_DB="$1"
INPUT_QUERY="$2"
OUTPUT_RESULTS="$3"

echo "🔍 Querying vector database..." >&2

./venv/bin/python3 - "$INPUT_DB" "$INPUT_QUERY" "$OUTPUT_RESULTS" <<'PYTHON'
import sys
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

db_file = sys.argv[1]
query_file = sys.argv[2]
output_file = sys.argv[3]

# Load vector database
with open(db_file) as f:
    db = json.load(f)

# Load query
with open(query_file) as f:
    query = f.read().strip()

# Get stored vectors and texts
vectors = np.array(db['vectors'])
chunks = db['chunks']
texts = [chunk['text'] for chunk in chunks]

# Generate query embedding using same vectorizer
all_texts = texts + [query]
vectorizer = TfidfVectorizer(max_features=db['dimension'])
all_embeddings = vectorizer.fit_transform(all_texts).toarray()
query_embedding = all_embeddings[-1:]
doc_embeddings = all_embeddings[:-1]

# Find most similar chunks
similarities = cosine_similarity(query_embedding, doc_embeddings)[0]
top_k = min(3, len(similarities))
top_indices = np.argsort(similarities)[-top_k:][::-1]

# Prepare results
results = {
    "query": query,
    "results": [
        {
            "rank": i + 1,
            "chunk_id": chunks[idx]['chunk_id'],
            "source": chunks[idx]['source'],
            "text": chunks[idx]['text'],
            "similarity": float(similarities[idx])
        }
        for i, idx in enumerate(top_indices)
    ],
    "total_searched": len(chunks)
}

# Save results
with open(output_file, 'w') as f:
    json.dump(results, f, indent=2)

print(f"✓ Found {len(results['results'])} relevant chunks", file=sys.stderr)
PYTHON

exit $?
