#!/bin/bash
echo "🔀 Merging data..." >&2
./venv/bin/python3 - "$@" <<'PYTHON'
import sys, pandas as pd
input_files = sys.argv[1:-1]
output_file = sys.argv[-1]
dfs = [pd.read_csv(f) for f in input_files]
merged = pd.concat(dfs, ignore_index=True)
merged.to_csv(output_file, index=False)
print(f"✓ Merged {len(merged)} total records from {len(input_files)} sources", file=sys.stderr)
PYTHON
exit $?
