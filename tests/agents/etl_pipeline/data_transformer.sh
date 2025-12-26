#!/bin/bash
INPUT_JSON="$1"
OUTPUT_CSV="$2"
echo "⚙️ Transforming data..." >&2
./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_CSV" <<'PYTHON'
import sys, json, pandas as pd
input_file, output_file = sys.argv[1], sys.argv[2]
with open(input_file) as f:
    data = json.load(f)

df = pd.DataFrame(data['records'])
df['source'] = data['source']

# Convert numeric columns if they exist
numeric_cols = ['value', 'price', 'quantity', 'stock']
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

df.to_csv(output_file, index=False)
print(f"✓ Transformed {len(df)} records", file=sys.stderr)
PYTHON
exit $?
