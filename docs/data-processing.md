# Security Telemetry Processing

## 1. Overview

The Python processing utility prepares synthetic security telemetry for ingestion into Azure Monitor by parsing, validating, normalizing, and classifying individual event records.

## 2. Processing Workflow

The src/process_events.py utility performs the following operations:

1. Loads the security event schema.
2. Reads individual records from the source NDJSON file.
3. Handles malformed JSON through exception handling.
4. Validates parsed records against the JSON schema.
5. Detects duplicate event identifiers using a Python set.
6. Normalizes accepted event timestamps to UTC.
7. Preserves original event chronology in the EventTime field.
8. Generates normalized telemetry, rejected-record reports, and processing statistics.

### Timestamp Preservation

During Azure ingestion verification, historical TimeGenerated values were found to have been replaced.

The normalization function was updated to populate EventTime with the normalized original event timestamp.

Maintaining a dedicated event timestamp allows analysts to reconstruct security event chronology independently of Azure ingestion timing.

## 3. Dependencies

The processor uses a project-specific Python virtual environment to isolate dependencies.

- Python
- jsonschema
- Python standard library modules: json, datetime, pathlib

Installed package versions are recorded in requirements.txt.

## 4. Output Files

| File | Purpose |
|---|---|
| normalized-events.ndjson | Validated and normalized security telemetry |
| rejected-events.json | Preserved invalid, duplicate, and malformed records |
| processing-report.json | Processing statistics and record accounting |

Generated files are stored in sample-data/processed/.

## 5. Testing and Verification

### Baseline Testing

| Classification | Actual |
|---|---:|
| Source records | 100 |
| Parsed records | 100 |
| Accepted records | 100 |
| Invalid records | 0 |
| Duplicate records | 0 |
| Malformed records | 0 |

### Timestamp Normalization

A timestamp containing a UTC offset was successfully converted to UTC without modifying the original source record.

The updated processor also generated the EventTime field while retaining the normalized TimeGenerated value.

### Negative Testing

A separate five-record test dataset was created to verify rejection handling.

| Classification | Expected | Actual |
|---|---:|---:|
| Accepted | 2 | 2 |
| Invalid | 1 | 1 |
| Duplicate | 1 | 1 |
| Malformed | 1 | 1 |

The processor continued operating after encountering malformed JSON, demonstrating successful record-level exception handling.

Negative testing evidence is preserved in the evidence directory.

### Encoding Compatibility

Testing identified a UTF-8 Byte Order Mark (BOM) introduced during test file generation.

The processor was updated to use utf-8-sig when reading NDJSON files.

## 6. Security Considerations

- Original source telemetry remains unchanged.
- Rejected records are preserved for investigation.
- Duplicate identifiers are tracked without modifying original records.
- Specific exception handling prevents malformed JSON from interrupting subsequent record processing.
- Original event chronology is preserved independently of Azure ingestion timing.
- Project dependencies are isolated from other Python environments.

## 7. Known Limitations

- Generated output files are overwritten on subsequent executions.
- Duplicate detection is limited to individual processing runs.
- Comprehensive automated testing and detailed per-record rejection reasons remain future improvements.
- The processor is designed for batch processing rather than continuous telemetry collection.

## 8. Implementation Status

**November 24, 2026:** Local processing implemented and baseline and negative tests passed.

**November 26, 2026:** Timestamp preservation implemented, normalized output regenerated, and corrected telemetry successfully ingested and investigated using KQL.

The processing utility satisfies the defined requirements of the security telemetry ingestion lab.