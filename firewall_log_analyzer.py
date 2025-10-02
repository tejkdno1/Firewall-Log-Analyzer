#!/usr/bin/env python3
"""firewall_log_analyzer.py

Simple firewall log analyzer for beginner pentesting / SOC practice.
Parses basic logs and outputs summary + CSV report.
"""
import argparse
import re
import csv
from collections import Counter, defaultdict
from datetime import datetime

LOG_LINE_RE = re.compile(
    r'(?P<ts>\S+)\s+(?P<action>ALLOW|DENY|allowed|denied)\s+SRC=(?P<src>[^:\s]+):(?P<srcport>\d+)\s+DST=(?P<dst>[^:\s]+):(?P<dstport>\d+)\s+proto=(?P<proto>\S+)',
    re.IGNORECASE
)

def parse_line(line):
    m = LOG_LINE_RE.search(line)
    if not m:
        return None
    data = m.groupdict()
    # normalize
    try:
        ts = datetime.fromisoformat(data['ts'])
    except Exception:
        ts = data['ts']
    return {
        'timestamp': ts,
        'action': data['action'].upper(),
        'src_ip': data['src'],
        'src_port': int(data['srcport']),
        'dst_ip': data['dst'],
        'dst_port': int(data['dstport']),
        'proto': data['proto'].upper(),
    }

def analyze(log_path):
    counts_by_ip = Counter()
    action_counter = Counter()
    dest_ports = Counter()
    details = []
    with open(log_path, 'r', encoding='utf-8') as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            parsed = parse_line(ln)
            if not parsed:
                continue
            counts_by_ip[parsed['src_ip']] += 1
            action_counter[parsed['action']] += 1
            dest_ports[parsed['dst_port']] += 1
            details.append(parsed)
    return {
        'counts_by_ip': counts_by_ip,
        'action_counter': action_counter,
        'dest_ports': dest_ports,
        'details': details
    }

def save_csv(details, out_path):
    keys = ['timestamp','action','src_ip','src_port','dst_ip','dst_port','proto']
    with open(out_path, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=keys)
        writer.writeheader()
        for d in details:
            row = d.copy()
            # stringify timestamp if datetime
            if hasattr(row['timestamp'], 'isoformat'):
                row['timestamp'] = row['timestamp'].isoformat()
            writer.writerow(row)

def save_summary(result, out_txt):
    lines = []
    lines.append('=== Firewall Log Analyzer Summary ===')
    lines.append(f"Total unique source IPs: {len(result['counts_by_ip'])}")
    lines.append('Top source IPs:')
    for ip, c in result['counts_by_ip'].most_common(10):
        lines.append(f'  {ip}: {c}')
    lines.append('Action counts:')
    for action, c in result['action_counter'].most_common():
        lines.append(f'  {action}: {c}')
    lines.append('Top destination ports:')
    for p, c in result['dest_ports'].most_common(10):
        lines.append(f'  {p}: {c}')
    txt = '\n'.join(lines)
    with open(out_txt, 'w', encoding='utf-8') as fh:
        fh.write(txt)
    return txt

def main():
    parser = argparse.ArgumentParser(description='Firewall Log Analyzer - simple')
    parser.add_argument('--log', '-l', required=True, help='Path to log file to analyze')
    parser.add_argument('--out', '-o', default='report.csv', help='CSV output path')
    parser.add_argument('--summary', '-s', default='summary.txt', help='Text summary path')
    args = parser.parse_args()
    res = analyze(args.log)
    save_csv(res['details'], args.out)
    summary_text = save_summary(res, args.summary)
    print('Analysis complete.')
    print(summary_text)

if __name__ == '__main__':
    main()
