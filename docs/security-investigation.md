# Security Telemetry Validation and Investigation

## 1. Overview

`Security telemetry` ingested into `Azure Log Analytics` was validated and investigated using `Kusto Query Language (KQL)`. Testing focused on data completeness, timestamp integrity, event uniqueness, and identification of predefined suspicious activity within the synthetic dataset.

## 2. Timestamp Integrity

Initial validation identified that Azure had replaced historical `TimeGenerated` values, preventing accurate reconstruction of event chronology.

The following corrective measures were implemented:

- Updated the Python normalization function to preserve original event timestamps in a dedicated `EventTime` field.
- Extended the Log Analytics `custom table schema`.
- Updated the `Data Collection Rule` through an ARM template deployment.
- Resubmitted the 100 normalized security events.
- Validated the corrected dataset using KQL.

### Validation Results

| Metric | Result |
|---|---|
| Total stored records | 200 |
| Original records | 100 |
| Corrected records | 100 |
| Unique corrected event identifiers | 100 |
| Unique corrected timestamps | 100 |
| Earliest event | 2026-11-22 12:00 UTC |
| Latest event | 2026-11-22 17:01 UTC |

The original ingestion batch was retained for comparison. Investigation queries excluded records without a populated `EventTime` field.

## 3. Authentication Investigation

Analysis identified five consecutive authentication failures followed by a successful login.

- **Account:** compromised.test
- **Source IP:** 198.51.100.25
- **Event identifiers:** AUTH-0035 through AUTH-0040
- **Investigation window:** 13:50–13:55 UTC

The observed sequence is consistent with a potential brute-force account compromise scenario. All six events matched the predefined synthetic ground truth.

## 4. Network Investigation

Nine denied network connections were identified, including three high-severity attempts originating from `10.10.10.99` and targeting `10.10.30.10`.

| Event ID | Destination Port | Associated Service |
|---|---:|---|
| NET-0033 | 3389 | RDP |
| NET-0034 | 445 | SMB |
| NET-0035 | 1433 | SQL Server |

The activity is consistent with attempted reconnaissance or lateral movement against restricted infrastructure. All three targeted connections were denied.

## 5. Endpoint Investigation

Two elevated-severity endpoint security events were identified on workstation `NFS-WS-099`.

| Event ID | Process | Result | Severity |
|---|---|---|---|
| END-0024 | suspicious.exe | Detected | High |
| END-0025 | unknown_payload.exe | Blocked | Critical |

Both events occurred within one minute of each other, demonstrating the value of chronological endpoint investigation.

## 6. Limitations

- All telemetry was synthetically generated.
- Detection results do not independently establish successful compromise.
- The original ingestion batch remains in the workspace.
- Timestamp counts and boundaries were validated, but individual timestamps were not exhaustively compared against the source.
- Automated alerting and incident response were outside the project scope.

## 7. Conclusion

The security telemetry pipeline successfully demonstrated Python-based event processing, authenticated Azure ingestion, timestamp preservation, centralized log storage, and KQL-based security investigation.

All three predefined suspicious activity scenarios were successfully identified and matched against the synthetic ground truth.