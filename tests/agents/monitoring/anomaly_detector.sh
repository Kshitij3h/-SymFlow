#!/bin/bash
# Anomaly Detector Agent - Detects anomalies in metrics

INPUT_JSON="$1"
OUTPUT_JSON="$2"

echo "🔍 Detecting anomalies..." >&2

./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load metrics
with open(input_file) as f:
    metrics = json.load(f)

# Detect anomalies based on thresholds
anomalies = []

if metrics['cpu_percent'] > 80:
    anomalies.append({
        "type": "cpu",
        "severity": "high",
        "value": metrics['cpu_percent'],
        "threshold": 80,
        "message": f"CPU usage at {metrics['cpu_percent']:.1f}% exceeds threshold"
    })

if metrics['memory_percent'] > 85:
    anomalies.append({
        "type": "memory",
        "severity": "high",
        "value": metrics['memory_percent'],
        "threshold": 85,
        "message": f"Memory usage at {metrics['memory_percent']:.1f}% exceeds threshold"
    })

if metrics['disk_percent'] > 90:
    anomalies.append({
        "type": "disk",
        "severity": "critical",
        "value": metrics['disk_percent'],
        "threshold": 90,
        "message": f"Disk usage at {metrics['disk_percent']:.1f}% is critical"
    })

result = {
    "anomalies": anomalies,
    "count": len(anomalies),
    "timestamp": metrics['timestamp']
}

with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Detected {len(anomalies)} anomalies", file=sys.stderr)
PYTHON

exit $?
