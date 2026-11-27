# Security Telemetry Ingestion Architecture

## 1. Architecture Overview

The security telemetry ingestion pipeline collects, parses, validates, and normalizes security event records for centralized storage and investigation using Kusto Query Language (KQL).

The lab represents the security monitoring environment of Northstar Financial Services using synthetic authentication, network, and endpoint telemetry.

### Architecture Diagram

```mermaid
flowchart TD
    A[Synthetic Event Generator] --> B[Raw NDJSON Telemetry]
    B --> C[Python Processing Utility]
    D[JSON Schema] --> C
    C --> E[Rejected Records]
    C --> F[Normalized Telemetry]
    C --> G[Processing Report]
    F --> H[Python Ingestion Client]
    I[Microsoft Entra ID] -->|Access Token| H
    H -->|HTTPS| J[Azure Monitor Logs Ingestion API / DCE]
    K[Data Collection Rule] -.->|Schema and Routing| J
    J --> L[Log Analytics Custom Table]
    L --> M[KQL Security Investigations]
    M --> N[Ground Truth Verification]
```

## 2. Telemetry Sources

The pipeline processes three categories of synthetic security events.

| Event Category | Records | Representative Sources |
|---|---:|---|
| Authentication | 40 | Identity providers and enterprise applications |
| Network | 35 | Firewalls, routers, switches, and IDS/IPS |
| Endpoint | 25 | Workstations, operating systems, and endpoint security agents |
| **Total** | **100** | |

Authentication telemetry provides visibility into successful and failed sign-in attempts.

Network telemetry represents connection attempts, allowed and denied traffic, and activity across network segments.

Endpoint telemetry represents process execution, malware detections, and security alerts.

All records are synthetically generated. No production systems or sensitive organizational telemetry are used.

## 3. Data Processing

The Python processing utility performs the following operations:

1. Reads individual records from the source NDJSON file.
2. Parses JSON and handles malformed records.
3. Validates records against the event schema.
4. Identifies duplicate event identifiers.
5. Normalizes timestamps to UTC.
6. Preserves original event chronology in the EventTime field.
7. Separates accepted and rejected records.
8. Generates normalized telemetry and processing reports.

### Data Integrity and Error Handling

Original telemetry remains unchanged. Invalid, malformed, and duplicate records are preserved separately rather than silently discarded.

Maintaining rejected records supports troubleshooting, forensic analysis, and investigation of potential data integrity issues.

### Retention Considerations

Production retention policies should balance investigative requirements, storage costs, privacy obligations, and sensitive information exposure.

## 4. Azure Ingestion

The Python ingestion client submits normalized telemetry through the Azure Monitor Logs Ingestion API.

A dedicated Microsoft Entra application identity authenticates the client. The associated service principal receives ingestion authorization through Azure role-based access control.

The Data Collection Endpoint provides the ingestion endpoint, while the Data Collection Rule defines the incoming schema, transformation, and destination.

### Azure Resources

| Resource | Name |
|---|---|
| Resource group | rg-security-log-lab |
| Log Analytics workspace | law-security-log-lab |
| Data Collection Endpoint | dce-security-log-lab |
| Data Collection Rule | dcr-security-log-lab |
| Custom table | SecurityTelemetry_CL |
| Entra application | app-security-log-ingestion |

### Ingestion Verification

A successful API response confirms request acceptance but does not independently establish that every record is available for querying.

KQL verification was used to confirm record counts, event distribution, unique event identifiers, and timestamp boundaries.

## 5. Storage and Investigation

Validated telemetry is stored in the SecurityTelemetry_CL custom table within Azure Log Analytics.

### Timestamp Preservation

Initial ingestion identified a timestamp integrity issue in which historical TimeGenerated values were replaced by Azure.

The pipeline was updated to preserve original event timestamps in a dedicated EventTime field. The destination table and Data Collection Rule were extended to accommodate this field.

Investigation queries use EventTime to reconstruct original event chronology.

### Security Investigations

KQL queries were developed to investigate:

- Repeated authentication failures.
- Failed authentication attempts followed by a successful login.
- Denied network connections to restricted infrastructure.
- High-severity and critical endpoint security events.

Investigation results were compared against the synthetic ground-truth dataset.

All three predefined suspicious activity scenarios were successfully identified.

## 6. Security Considerations

### Encryption in Transit

Telemetry is transmitted through HTTPS using Transport Layer Security (TLS).

### Authentication

The ingestion client uses Microsoft Entra application authentication through the Azure Identity SDK.

Credentials are supplied through temporary environment variables rather than hardcoded into source files.

### Authorization and Least Privilege

The ingestion application's service principal is assigned the Monitoring Metrics Publisher role at the Data Collection Rule resource scope.

This restricts ingestion authorization without granting broader administrative permissions.

### Telemetry Confidentiality and Integrity

Original records are preserved, validation failures are documented, and accepted telemetry is verified after ingestion.

The repository contains synthetic telemetry rather than sensitive production records.

### Credential Management

Client secrets must not be committed to source control or included in published evidence. Temporary lab credentials are designated for revocation during project cleanup.

## 7. Implementation Status

**November 27, 2026 — Technical implementation complete.**

| Component | Status |
|---|---|
| Synthetic telemetry generation | Complete |
| JSON event schema | Complete |
| Python validation and normalization | Complete |
| Rejected-record handling | Complete |
| Baseline and negative testing | Complete |
| Azure infrastructure | Complete |
| Application authentication and RBAC | Complete |
| Authenticated telemetry ingestion | Complete |
| Timestamp preservation | Complete |
| KQL investigation queries | Complete |
| Ground truth verification | Complete |

### Known Limitations

- Telemetry is synthetic rather than continuously collected from production systems.
- Duplicate detection is limited to individual processing runs.
- Repeated ingestion can introduce duplicate records.
- Exhaustive individual field reconciliation has not been performed.
- Automated alerting and incident response are outside the project scope.

The completed lab demonstrates an end-to-end security telemetry ingestion and investigation workflow.