#!/bin/bash
# Logger Agent - Creates audit log

INPUT_ANOMALIES="$1"
INPUT_ALERTS="$2"
OUTPUT_LOG="$3"

echo "📝 Logging results..." >&2

./venv/bin/python3 - "$INPUT_ANOMALIES" "$INPUT_ALERTS" "$OUTPUT_LOG" <<'PYTHON'
import sys
import json

anomalies_file = sys.argv[1]
alerts_file = sys.argv[2]
output_file = sys.argv[3]

# Load data
with open(anomalies_file) as f:
    anomalies = json.load(f)

with open(alerts_file) as f:
    alerts = json.load(f)

# Create audit log
log = {
    "event_type": "monitoring_cycle",
    "anomalies": anomalies,
    "alerts": alerts,
    "summary": {
        "total_anomalies": anomalies['count'],
        "alerts_sent": alerts['alerts_sent'],
        "severity_breakdown": {}
    },
    "logged_at": alerts['timestamp']
}

# Count severity levels
for anomaly in anomalies['anomalies']:
    severity = anomaly['severity']
    log['summary']['severity_breakdown'][severity] = log['summary']['severity_breakdown'].get(severity, 0) + 1

with open(output_file, 'w') as f:
    json.dump(log, f, indent=2)

print("✓ Audit log created", file=sys.stderr)
print(f"✓ Logged {anomalies['count']} anomalies and {alerts['alerts_sent']} alerts", file=sys.stderr)
PYTHON

exit $?
