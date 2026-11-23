
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "sample-data" / "security-events.ndjson"
TRUTH = ROOT / "tests" / "ground-truth.json"

start = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
events = []
scenarios = {}

def add_event(category, minute, action, result, severity="Informational", **fields):
    prefix = {"Authentication": "AUTH", "Network": "NET", "Endpoint": "END"}[category]
    event = {
        "EventId": f"{prefix}-{sum(e['EventType'] == category for e in events) + 1:04d}",
        "TimeGenerated": (start + timedelta(minutes=minute)).isoformat().replace("+00:00", "Z"),
        "EventType": category,
        "SourceSystem": {
            "Authentication": "IdentityProvider",
            "Network": "Firewall",
            "Endpoint": "EndpointProtection"
        }[category],
        "Action": action,
        "Result": result,
        "Severity": severity,
        "Description": fields.pop("Description", f"{category} event: {action} - {result}"),
        **fields
    }
    events.append(event)
    return event["EventId"]

# Authentication: 34 normal + 6 suspicious
for i in range(34):
    add_event(
        "Authentication", i * 3, "Login",
        "Success" if i % 5 else "Failure",
        Username=f"user{i % 8 + 1}",
        DeviceName=f"NFS-WS-{i % 8 + 1:03d}",
        SourceIP=f"10.10.10.{20 + i % 8}",
        DestinationIP="10.10.20.10",
        DestinationPort=443,
        Protocol="TCP"
    )

ids = []
for minute in range(110, 115):
    ids.append(add_event(
        "Authentication", minute, "Login", "Failure", "Medium",
        Username="compromised.test",
        DeviceName="NFS-WS-099",
        SourceIP="198.51.100.25",
        DestinationIP="10.10.20.10",
        DestinationPort=443,
        Protocol="TCP"
    ))

ids.append(add_event(
    "Authentication", 115, "Login", "Success", "High",
    Username="compromised.test",
    DeviceName="NFS-WS-099",
    SourceIP="198.51.100.25",
    DestinationIP="10.10.20.10",
    DestinationPort=443,
    Protocol="TCP"
))
scenarios["authentication_failure_then_success"] = ids

# Network: 32 normal + 3 suspicious
for i in range(32):
    add_event(
        "Network", 150 + i * 2, "Connect",
        "Allowed" if i % 6 else "Denied",
        SourceIP=f"10.10.10.{20 + i % 8}",
        DestinationIP="10.10.20.10",
        DestinationPort=443,
        Protocol="TCP"
    )

ids = []
for minute, port in [(220, 3389), (221, 445), (222, 1433)]:
    ids.append(add_event(
        "Network", minute, "Connect", "Denied", "High",
        SourceIP="10.10.10.99",
        DestinationIP="10.10.30.10",
        DestinationPort=port,
        Protocol="TCP",
        Description="Denied connection attempt to restricted network segment"
    ))
scenarios["restricted_segment_access"] = ids

# Endpoint: 23 normal + 2 suspicious
for i in range(23):
    add_event(
        "Endpoint", 250 + i * 2, "ProcessExecution",
        "Allowed", "Informational",
        DeviceName=f"NFS-WS-{i % 8 + 1:03d}",
        ProcessName="explorer.exe"
    )

ids = []
ids.append(add_event(
    "Endpoint", 300, "MalwareDetection", "Detected", "High",
    DeviceName="NFS-WS-099",
    ProcessName="suspicious.exe",
    Description="Synthetic malware detection"
))
ids.append(add_event(
    "Endpoint", 301, "ProcessExecution", "Blocked", "Critical",
    DeviceName="NFS-WS-099",
    ProcessName="unknown_payload.exe",
    Description="Synthetic suspicious process execution"
))
scenarios["endpoint_security_alerts"] = ids

# Sort chronologically and write NDJSON
events.sort(key=lambda e: e["TimeGenerated"])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", encoding="utf-8") as f:
    for event in events:
        f.write(json.dumps(event) + "\n")

TRUTH.parent.mkdir(parents=True, exist_ok=True)
TRUTH.write_text(json.dumps(scenarios, indent=2), encoding="utf-8")

print(f"Generated {len(events)} synthetic events")
for category in ("Authentication", "Network", "Endpoint"):
    print(f"{category}: {sum(e['EventType'] == category for e in events)}")
print(f"Dataset: {OUTPUT}")
print(f"Ground truth: {TRUTH}")