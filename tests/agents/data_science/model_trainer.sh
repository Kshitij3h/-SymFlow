#!/bin/bash
# Model Trainer Agent - Trains ML model

INPUT_CSV="$1"
OUTPUT_MODEL="$2"
OUTPUT_LOG="$3"

echo "🤖 Training model..." >&2

./venv/bin/python3 - "$INPUT_CSV" "$OUTPUT_MODEL" "$OUTPUT_LOG" <<'PYTHON'
import sys
import json
import pickle
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

input_file = sys.argv[1]
model_file = sys.argv[2]
log_file = sys.argv[3]

# Load features
df = pd.read_csv(input_file)

# Assume last column is target (or use 'salary' if exists)
if 'salary' in df.columns:
    y = df['salary']
    X = df.drop('salary', axis=1)
else:
    y = df.iloc[:, -1]
    X = df.iloc[:, :-1]

# Train model
model = RandomForestRegressor(n_estimators=10, random_state=42)
model.fit(X, y)

# Save model
with open(model_file, 'wb') as f:
    pickle.dump(model, f)

# Save training log
log = {
    "model_type": "RandomForestRegressor",
    "n_samples": len(X),
    "n_features": len(X.columns),
    "feature_names": list(X.columns),
    "target_name": y.name if hasattr(y, 'name') else "target"
}

with open(log_file, 'w') as f:
    json.dump(log, f, indent=2)

print(f"✓ Trained model on {len(X)} samples with {len(X.columns)} features", file=sys.stderr)
PYTHON

exit $?
