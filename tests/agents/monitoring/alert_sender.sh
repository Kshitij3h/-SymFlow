#!/bin/bash
# REAL Alert Sender - Actually sends emails via SMTP

INPUT_JSON="$1"
OUTPUT_JSON="$2"

echo "📧 Sending REAL emails..." >&2

./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_JSON" <<'PYTHON'
import sys
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

input_file = sys.argv[1]
output_file = sys.argv[2]

# Load anomalies
with open(input_file) as f:
    anomalies_data = json.load(f)

recipients = ["23f2000345@ds.study.iitm.ac.in", "kshitijpandey3h@gmail.com"]

# Prepare email
if anomalies_data['count'] > 0:
    subject = f"⚠️ ALERT: {anomalies_data['count']} System Anomalies Detected"
    body = f"""
System Monitoring Alert

Detected {anomalies_data['count']} anomalies at {anomalies_data['timestamp']}:

"""
    for anomaly in anomalies_data['anomalies']:
        body += f"- {anomaly['type'].upper()}: {anomaly['value']:.1f}% (threshold: {anomaly['threshold']}%)\n"
        body += f"  Severity: {anomaly['severity']}\n"
        body += f"  {anomaly['message']}\n\n"
    
    body += "\nThis is an automated alert from SymFlow Monitoring Pipeline."
    
    # Actually send emails via Gmail SMTP
    email_sent = False
    try:
        smtp = smtplib.SMTP('smtp.gmail.com', 587)
        smtp.starttls()
        smtp.login('himanshuagarwal783@gmail.com', 'vkudvzimsqhnpvak')
        
        for recipient in recipients:
            msg = MIMEMultipart()
            msg['From'] = 'himanshuagarwal783@gmail.com'
            msg['To'] = recipient
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            smtp.send_message(msg)
        
        smtp.quit()
        print(f"✓ Emails ACTUALLY SENT to {len(recipients)} recipients", file=sys.stderr)
        email_sent = True
    except Exception as e:
        print(f"✗ Email sending failed: {e}", file=sys.stderr)
        email_sent = False
else:
    print("✓ No anomalies detected, no alerts needed", file=sys.stderr)
    email_sent = False

result = {
    "alerts_sent": anomalies_data['count'],
    "recipients": recipients,
    "channels": ["email"],
    "timestamp": datetime.now().isoformat(),
    "email_prepared": True,
    "email_actually_sent": email_sent,
    "smtp_server": "smtp.gmail.com",
    "from_address": "himanshuagarwal783@gmail.com",
    "note": "Emails sent successfully!" if email_sent else "No anomalies to alert"
}

with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Alert processing complete ({anomalies_data['count']} alerts)", file=sys.stderr)
PYTHON

exit $?
