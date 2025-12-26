#!/bin/bash
# REAL Metrics Collector - Collects actual system metrics

INPUT_CONFIG="$1"
OUTPUT_JSON="$2"

echo "📊 Collecting REAL system metrics..." >&2

./venv/bin/python3 - "$INPUT_CONFIG" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import psutil
from datetime import datetime

config_file = sys.argv[1]
output_file = sys.argv[2]

# Collect REAL system metrics
metrics = {
    "cpu_percent": round(psutil.cpu_percent(interval=1), 2),
    "memory_percent": round(psutil.virtual_memory().percent, 2),
    "disk_percent": round(psutil.disk_usage('/').percent, 2),
    "network_sent_mb": round(psutil.net_io_counters().bytes_sent / (1024**2), 2),
    "network_recv_mb": round(psutil.net_io_counters().bytes_recv / (1024**2), 2),
    "process_count": len(psutil.pids()),
    "timestamp": datetime.now().isoformat()
}

with open(output_file, 'w') as f:
    json.dump(metrics, f, indent=2)

print(f"✓ Collected REAL metrics: CPU={metrics['cpu_percent']}%, Memory={metrics['memory_percent']}%, Disk={metrics['disk_percent']}%", file=sys.stderr)
PYTHON

exit $?
