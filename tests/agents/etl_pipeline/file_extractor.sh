#!/bin/bash
INPUT_DIR="$1"
OUTPUT_JSON="$2"
echo "📁 Extracting from files..." >&2
./venv/bin/python3 - "$INPUT_DIR" "$OUTPUT_JSON" <<'PYTHON'
import sys, json, os, csv
input_dir, output_file = sys.argv[1], sys.argv[2]
records = []
for filename in os.listdir(input_dir):
    if filename.endswith('.csv'):
        with open(os.path.join(input_dir, filename)) as f:
            reader = csv.DictReader(f)
            records.extend(list(reader))
data = {"source": "Files", "records": records}
with open(output_file, 'w') as f:
    json.dump(data, f, indent=2)
print(f"✓ Extracted {len(records)} records from files", file=sys.stderr)
PYTHON
exit $?
