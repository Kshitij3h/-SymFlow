#!/bin/bash
# Feature Engineer Agent - Creates new features

INPUT_CSV="$1"
OUTPUT_CSV="$2"

echo "⚙️ Engineering features..." >&2

./venv/bin/python3 - "$INPUT_CSV" "$OUTPUT_CSV" <<'PYTHON'
import sys
import pandas as pd

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load data
df = pd.read_csv(input_file)

# Create new features
if 'salary' in df.columns and 'experience' in df.columns:
    df['salary_per_year_exp'] = df['salary'] / (df['experience'] + 1)

if 'age' in df.columns and 'experience' in df.columns:
    df['career_start_age'] = df['age'] - df['experience']

# One-hot encode categorical variables
categorical_cols = df.select_dtypes(include=['object']).columns
df = pd.get_dummies(df, columns=categorical_cols, prefix=categorical_cols)

# Save features
df.to_csv(output_file, index=False)

print(f"✓ Created {len(df.columns)} features", file=sys.stderr)
PYTHON

exit $?
