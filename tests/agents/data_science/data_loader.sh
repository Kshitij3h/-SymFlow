#!/bin/bash
# Data Loader Agent - Loads and validates CSV data

INPUT_CSV="$1"
OUTPUT_CSV="$2"

echo "📊 Loading data from $INPUT_CSV..." >&2

./venv/bin/python3 - "$INPUT_CSV" "$OUTPUT_CSV" <<'PYTHON'
import sys
import pandas as pd

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load CSV
df = pd.read_csv(input_file)

print(f"✓ Loaded {len(df)} rows, {len(df.columns)} columns", file=sys.stderr)
print(f"  Columns: {', '.join(df.columns)}", file=sys.stderr)

# Basic validation
if df.empty:
    print("Error: Empty dataset", file=sys.stderr)
    sys.exit(1)

# Save loaded data
df.to_csv(output_file, index=False)
print(f"✓ Data validated and saved", file=sys.stderr)
PYTHON

exit $?
