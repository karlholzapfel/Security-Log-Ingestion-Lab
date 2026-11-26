import json
from jsonschema import Draft202012Validator, FormatChecker
from datetime import datetime, timezone


events = []
valid_events = []
invalid_events = []

def normalize_event(event):
    normalized = event.copy()
    normal_time = normalized["TimeGenerated"]
    new_time = datetime.fromisoformat(normal_time)
    timestamp = new_time.astimezone(timezone.utc)
    formatted_timestamp = timestamp.isoformat()
    normalized["TimeGenerated"] = formatted_timestamp.replace("+00:00", "Z")
    normalized["EventTime"] = normalized["TimeGenerated"]
    return normalized



with open("schemas/event-schema.json", "r", encoding="utf-8") as schema_file:
    schema = json.load(schema_file)

with open("sample-data/security-events.ndjson", "r", encoding="utf-8-sig") as file:
    seen_ids = set ()
    duplicate_events = []
    malformed_events = []
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for line in file:
        try:
            event = json.loads(line)
        except json.JSONDecodeError as error:
            malformed_events.append(line)
            print("Parsing Error:", str(error))
            continue 

        events.append(event)

        if validator.is_valid(event):
            event_id = event["EventId"] 
    
            if event_id not in seen_ids:
                valid_events.append(normalize_event(event))
                seen_ids.add(event_id)
            else:
               duplicate_events.append(event)
        else:
          invalid_events.append(event)

    print("Total Parsed Records:", len(events))
    print("Valid Records:", len(valid_events))
    print("Invalid Records:", len(invalid_events)) 
    print("Duplicate Records:", len(duplicate_events))
    print("Malformed Records:", len(malformed_events))




from pathlib import Path

output_dir = Path("sample-data/processed")
output_dir.mkdir(parents=True, exist_ok=True)


# Write normalized events
with open(output_dir / "normalized-events.ndjson", "w", encoding="utf-8") as output:
    for event in valid_events:
        output.write(json.dumps(event) + "\n")

# Preserve rejected records
rejected = {
    "invalid": invalid_events,
    "duplicates": duplicate_events,
    "malformed": malformed_events
}

with open(output_dir / "rejected-events.json", "w", encoding="utf-8") as output:
    json.dump(rejected, output, indent=4)

# Generate processing report
report = {
    "total_source_records": len(events) + len(malformed_events),
    "parsed_records": len(events),
    "accepted_records": len(valid_events),
    "invalid_records": len(invalid_events),
    "duplicate_records": len(duplicate_events),
    "malformed_records": len(malformed_events)
}

with open(output_dir / "processing-report.json", "w", encoding="utf-8") as output:
    json.dump(report, output, indent=4)

print("Output files generated successfully.")