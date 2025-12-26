#!/bin/bash
# Vector Store Agent - Stores vectors in database

INPUT_EMBEDDINGS="$1"
INPUT_CHUNKS="$2"
OUTPUT_DB="$3"

echo "💾 Storing vectors..." >&2

./venv/bin/python3 - "$INPUT_EMBEDDINGS" "$INPUT_CHUNKS" "$OUTPUT_DB" <<'PYTHON'
import sys
import json
import numpy as np

embeddings_file = sys.argv[1]
chunks_file = sys.argv[2]
output_file = sys.argv[3]

# Load embeddings and chunks
embeddings = np.load(embeddings_file)
with open(chunks_file) as f:
    chunks_data = json.load(f)

# Create vector database (simple JSON format)
vector_db = {
    "vectors": embeddings.tolist(),
    "chunks": chunks_data['chunks'],
    "dimension": embeddings.shape[1],
    "count": len(embeddings)
}

# Save database
with open(output_file, 'w') as f:
    json.dump(vector_db, f, indent=2)

print(f"✓ Stored {len(embeddings)} vectors (dim={embeddings.shape[1]})", file=sys.stderr)
PYTHON

exit $?
