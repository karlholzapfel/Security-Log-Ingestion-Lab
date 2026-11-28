# Azure Security Telemetry Ingestion

## 1. Overview

The Azure ingestion infrastructure provides a centralized destination for validated and normalized security telemetry.

A Python ingestion client authenticates using a dedicated Microsoft Entra application identity and submits records through the Azure Monitor Logs Ingestion API.

## 2. Azure Infrastructure

| Resource | Name |
|---|---|
| Resource group | rg-security-log-lab |
| Log Analytics workspace | law-security-log-lab |
| Custom table | SecurityTelemetry_CL |
| Data Collection Endpoint | dce-security-log-lab |
| Data Collection Rule | dcr-security-log-lab |
| Entra application | app-security-log-ingestion |

All regional infrastructure was deployed in East US. The custom table uses the Analytics plan with 30-day retention.

## 3. Authentication and Authorization

The ingestion client uses Microsoft Entra application authentication through the Azure Identity SDK.

The application's service principal is assigned the Monitoring Metrics Publisher role at the Data Collection Rule resource scope.

This limits authorization to the required ingestion resource rather than granting broader subscription-level permissions.

### Environment Configuration

The ingestion client requires the following environment variables:

| Variable | Purpose |
|---|---|
| AZURE_TENANT_ID | Microsoft Entra directory identifier |
| AZURE_CLIENT_ID | Application identifier |
| AZURE_CLIENT_SECRET | Application authentication secret |
| AZURE_DCE_ENDPOINT | Logs ingestion endpoint |
| AZURE_DCR_IMMUTABLE_ID | Data Collection Rule immutable identifier |
| AZURE_DCR_STREAM | Configured input stream |

The configured stream is Custom-SecurityTelemetry_CL.

Environment variables configured within a PowerShell session must be reestablished when starting a new session.

Credential values are not included in this documentation.

## 4. Ingestion Configuration

The Data Collection Rule defines the incoming telemetry schema and routes records to the custom Log Analytics table.

### Final Telemetry Schema

| Field | Data Type |
|---|---|
| EventId | string |
| TimeGenerated | datetime |
| EventTime | datetime |
| EventType | string |
| SourceSystem | string |
| Action | string |
| Result | string |
| Severity | string |
| Description | string |
| Username | string |
| DeviceName | string |
| SourceIP | string |
| DestinationIP | string |
| DestinationPort | integer |
| Protocol | string |
| ProcessName | string |

### Data Flow

- Input stream: Custom-SecurityTelemetry_CL
- Destination table: SecurityTelemetry_CL
- Transport: HTTPS
- Client library: Azure Monitor Ingestion SDK

The Python ingestion client reads normalized NDJSON records and submits them to the configured ingestion endpoint.

### Timestamp Preservation

Initial ingestion revealed that Azure had replaced historical TimeGenerated values.

To preserve original event chronology:

1. The Python normalization function was updated to populate EventTime.
2. The custom Log Analytics table was extended with an EventTime datetime column.
3. The Data Collection Rule was updated through an ARM template deployment.
4. The normalized dataset was regenerated and submitted.
5. KQL queries verified corrected event timestamps.

Security investigation queries reference EventTime rather than relying exclusively on TimeGenerated.

## 5. Troubleshooting

| Issue | Resolution |
|---|---|
| Unregistered Microsoft.Insights provider | Registered the required resource provider |
| DNS resolution failure | Corrected the ingestion endpoint hostname |
| Ingestion authorization failure | Established the required DCR-scoped RBAC assignment |
| Missing environment variables | Reconfigured the temporary PowerShell session |
| Invalid client secret authentication | Created a valid client secret and assigned its value directly |
| Historical timestamp replacement | Added a dedicated EventTime field |
| Delayed query visibility | Allowed Azure ingestion processing to complete |

Authorization issues were resolved without expanding the application's permission scope.

The exact cause of the repeated client secret authentication failures was not conclusively established.

## 6. Ingestion Verification

### Initial Ingestion

| Metric | Expected | Actual |
|---|---:|---:|
| Total records | 100 | 100 |
| Authentication events | 40 | 40 |
| Network events | 35 | 35 |
| Endpoint events | 25 | 25 |
| Duplicate event identifiers | 0 | 0 |

### Corrected Ingestion

| Metric | Expected | Actual |
|---|---:|---:|
| Total stored records | 200 | 200 |
| Original batch | 100 | 100 |
| Corrected batch | 100 | 100 |
| Unique corrected event identifiers | 100 | 100 |
| Unique corrected timestamps | 100 | 100 |

The original ingestion batch was retained for comparison.

Investigation queries exclude original records using the following KQL filter:

```kusto
| where isnotnull(EventTime)
```

The corrected dataset preserved the expected event timestamp boundaries and supported successful investigation of all three predefined suspicious activity scenarios.

## 7. Security Considerations and Limitations

- Application authentication uses a dedicated service principal.
- Authorization is restricted to the Data Collection Rule resource scope.
- Credentials are supplied through environment variables.
- Telemetry is transmitted over HTTPS.
- Repeated ingestion executions can introduce duplicate records.
- Temporary client secrets require secure handling and revocation.
- Environment variables are not a substitute for managed secret storage in production environments.
- Exhaustive source-to-destination field reconciliation remains outside the completed validation scope.

## 8. Implementation Status

**November 25, 2026:** Azure ingestion infrastructure deployed, application authentication configured, telemetry submitted, and preliminary ingestion verification passed.

**November 26, 2026:** Timestamp preservation implemented, corrected telemetry submitted, and KQL security investigations successfully completed.

Azure ingestion satisfies the defined technical requirements of the lab.