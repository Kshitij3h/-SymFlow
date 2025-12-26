#!/bin/bash
# Model Evaluator Agent - Evaluates model performance

INPUT_CSV="$1"
INPUT_MODEL="$2"
OUTPUT_METRICS="$3"

echo "📈 Evaluating model..." >&2

./venv/bin/python3 - "$INPUT_CSV" "$INPUT_MODEL" "$OUTPUT_METRICS" <<'PYTHON'
import sys
import json
import pickle
import pandas as pd
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import numpy as np

input_file = sys.argv[1]
model_file = sys.argv[2]
metrics_file = sys.argv[3]

# Load data and model
df = pd.read_csv(input_file)
with open(model_file, 'rb') as f:
    model = pickle.load(f)

# Prepare data
if 'salary' in df.columns:
    y = df['salary']
    X = df.drop('salary', axis=1)
else:
    y = df.iloc[:, -1]
    X = df.iloc[:, :-1]

# Make predictions
y_pred = model.predict(X)

# Calculate metrics
metrics = {
    "rmse": float(np.sqrt(mean_squared_error(y, y_pred))),
    "mae": float(mean_absolute_error(y, y_pred)),
    "r2_score": float(r2_score(y, y_pred)),
    "n_samples": len(y)
}

# Save metrics
with open(metrics_file, 'w') as f:
    json.dump(metrics, f, indent=2)

print(f"✓ RMSE: {metrics['rmse']:.2f}, R²: {metrics['r2_score']:.3f}", file=sys.stderr)
PYTHON

exit $?
