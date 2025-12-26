#!/bin/bash
# Data Cleaner Agent - Removes duplicates and handles missing values

INPUT_CSV="$1"
OUTPUT_CSV="$2"

echo "🧹 Cleaning data..." >&2

./venv/bin/python3 - "$INPUT_CSV" "$OUTPUT_CSV" <<'PYTHON'
import sys
import pandas as pd

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load data
df = pd.read_csv(input_file)
original_rows = len(df)

# Remove duplicates
df = df.drop_duplicates()
duplicates_removed = original_rows - len(df)

# Handle missing values (fill with mean for numeric, mode for categorical)
for col in df.columns:
    if df[col].dtype in ['int64', 'float64']:
        df[col].fillna(df[col].mean(), inplace=True)
    else:
        df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 'Unknown', inplace=True)

# Save cleaned data
df.to_csv(output_file, index=False)

print(f"✓ Removed {duplicates_removed} duplicates", file=sys.stderr)
print(f"✓ Cleaned data: {len(df)} rows remaining", file=sys.stderr)
PYTHON

exit $?
