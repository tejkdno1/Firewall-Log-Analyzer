# Firewall Log Analyzer

A beginner-friendly Python tool to analyze firewall logs and produce a short report highlighting suspicious activity.

## Features
- Parse simple firewall logs (one entry per line)
- Count occurrences per source IP
- Detect top denied attempts (failed connections)
- Summarize top destination ports and protocols
- Export CSV report and a simple text summary

## Usage
1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the analyzer:
```bash
python3 firewall_log_analyzer.py --log sample_logs/sample_firewall.log --out report.csv
```

3. Open `report.csv` or view `summary.txt` created beside the input log.

## Sample Log Format
The analyzer expects plaintext logs with entries containing at least:
- timestamp
- action (ALLOW/DENY or allowed/denied)
- src IP and src port
- dst IP and dst port
Example:
```
2025-10-01T12:23:34 DENY SRC=203.0.113.45:52344 DST=10.0.0.4:22 proto=TCP
```

## Notes
This is a learning project — adapt the parser to your firewall's actual log format (pfSense, iptables, AWS VPC Flow logs, etc.).
# Firewall-Log-Analyzer
