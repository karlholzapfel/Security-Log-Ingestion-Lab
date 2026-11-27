# Security Log Ingestion & Analysis Lab

## Project Overview

An end-to-end security telemetry ingestion and investigation pipeline built using Python, Microsoft Azure Monitor, Log Analytics, and Kusto Query Language (KQL).

This project simulates a centralized security monitoring workflow for Northstar Financial Services, a fictional enterprise environment. It demonstrates how security telemetry can be generated, validated, normalized, securely ingested, and investigated to identify suspicious activity.

## Objectives

- Generate representative authentication, network, and endpoint telemetry.
- Implement schema-based validation and timestamp normalization.
- Preserve rejected records and identify duplicate event identifiers.
- Establish authenticated cloud ingestion using least-privilege authorization.
- Validate telemetry completeness and timestamp integrity.
- Investigate suspicious activity using KQL.
- Compare investigation results against predefined synthetic ground truth.

## Technologies

| Technology | Application |
|---|---|
| Python | Telemetry generation, processing, and ingestion |
| JSON Schema | Event structure and data validation |
| NDJSON | Source and normalized telemetry storage |
| Microsoft Azure Monitor | Cloud telemetry ingestion |
| Azure Log Analytics | Centralized security log storage |
| Microsoft Entra ID | Application authentication |
| Azure RBAC | Resource-scoped authorization |
| ARM Templates | Data Collection Rule modification |
| KQL | Security investigations and data validation |
| Git | Version control |

## Architecture

```mermaid
flowchart TD
    A[Synthetic Telemetry Generator] --> B[Raw NDJSON Records]
    B --> C[Python Processing Utility]
    D[JSON Schema] --> C
    C --> E[Rejected Records]
    C --> F[Processing Report]
    C --> G[Normalized Telemetry]
    G --> H[Python Ingestion Client]
    I[Microsoft Entra ID] -->|Access Token| H
    H -->|Authenticated HTTPS| J[Azure Monitor Logs Ingestion API / DCE]
    K[Data Collection Rule] -.->|Schema and Routing| J
    J --> L[Log Analytics Custom Table]
    L --> M[KQL Security Investigations]
    M --> N[Ground Truth Verification]
```

## Dataset

The project uses 100 synthetic security events representing three telemetry categories.

| Event Category | Records |
|---|---:|
| Authentication | 40 |
| Network | 35 |
| Endpoint | 25 |
| **Total** | **100** |

### Severity Distribution

| Severity | Records |
|---|---:|
| Informational | 89 |
| Medium | 5 |
| High | 5 |
| Critical | 1 |

The dataset includes deliberately generated suspicious activity for investigation and detection validation.

## Data Processing and Validation

The Python processing utility performs record-level parsing, schema validation, duplicate detection, timestamp normalization, and rejected-record handling.

### Baseline Processing Results

| Metric | Result |
|---|---:|
| Source records | 100 |
| Successfully parsed | 100 |
| Accepted records | 100 |
| Invalid records | 0 |
| Duplicate records | 0 |
| Malformed records | 0 |

### Negative Testing

A separate test dataset verified the processor's ability to distinguish valid, invalid, duplicate, and malformed records.

| Classification | Expected | Actual |
|---|---:|---:|
| Accepted | 2 | 2 |
| Invalid | 1 | 1 |
| Duplicate | 1 | 1 |
| Malformed | 1 | 1 |

Original telemetry and rejected records are preserved to support troubleshooting and investigative integrity.

## Azure Ingestion

Validated telemetry is submitted to Azure Monitor using a dedicated Python ingestion client.

The cloud implementation includes:

- Azure Resource Group
- Log Analytics Workspace
- Custom Analytics Table
- Data Collection Endpoint
- Data Collection Rule
- Microsoft Entra Application Registration
- Resource-scoped RBAC assignment

The ingestion application's service principal receives the Monitoring Metrics Publisher role at the Data Collection Rule scope.

Credentials are supplied through environment variables rather than hardcoded into source code.

## Engineering Challenge: Timestamp Integrity

Initial ingestion revealed that Azure had replaced historical TimeGenerated values, preventing accurate reconstruction of security event chronology.

The pipeline was subsequently updated to preserve original event timestamps in a dedicated EventTime field.

Corrective measures included:

- Updating the Python normalization function.
- Extending the destination table schema.
- Modifying the Data Collection Rule through an ARM template deployment.
- Resubmitting and validating corrected telemetry.

### Final Validation Results

| Metric | Result |
|---|---:|
| Total stored records | 200 |
| Original ingestion batch | 100 |
| Corrected ingestion batch | 100 |
| Unique corrected event identifiers | 100 |
| Unique corrected timestamps | 100 |

The original ingestion batch was retained for comparison. Investigation queries exclude records without a populated EventTime field.

## Security Investigations

### Authentication Activity

Five consecutive authentication failures followed by a successful login were identified for the same account and source IP address.

The sequence represents a simulated potential brute-force account compromise scenario.

### Restricted Network Access

Three high-severity denied connections were identified targeting restricted infrastructure.

| Destination Port | Associated Service |
|---|---|
| 3389 | RDP |
| 445 | SMB |
| 1433 | SQL Server |

The activity represents simulated reconnaissance or attempted lateral movement.

### Endpoint Security Events

Two elevated-severity endpoint events were identified on the same workstation within one minute.

| Process | Result | Severity |
|---|---|---|
| suspicious.exe | Detected | High |
| unknown_payload.exe | Blocked | Critical |

All three predefined suspicious activity scenarios were successfully identified and matched against the synthetic ground truth.

## Repository Structure

```text
Security-Log-Ingestion-Lab/
├── docs/
├── evidence/
├── queries/
├── sample-data/
│   └── processed/
├── schemas/
├── src/
│   ├── generate_events.py
│   ├── process_events.py
│   └── ingest_events.py
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Local Processing

Clone the repository and navigate to its root directory.

Create and activate a Python virtual environment using PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Generate and process the synthetic telemetry:

```powershell
python .\src\generate_events.py
python .\src\process_events.py
```

Review the generated telemetry and processing reports in sample-data/processed/.

### Azure Ingestion

Azure ingestion requires separately provisioned Azure resources, an authorized application identity, and the following environment variables:

- AZURE_TENANT_ID
- AZURE_CLIENT_ID
- AZURE_CLIENT_SECRET
- AZURE_DCE_ENDPOINT
- AZURE_DCR_IMMUTABLE_ID
- AZURE_DCR_STREAM

Configure these values for your own Azure environment before executing:

```powershell
python .\src\ingest_events.py
```

Execute the investigation queries in the queries directory using the configured Log Analytics workspace.

Azure resources may incur usage charges.

## Technical Documentation

- [Security Telemetry Architecture](docs/architecture.md)
- [Python Telemetry Processing](docs/data-processing.md)
- [Azure Security Telemetry Ingestion](docs/azure-ingestion.md)
- [Security Validation and Investigation](docs/security-investigation.md)
- [KQL Investigation Queries](queries/)
- [Validation and Investigation Evidence](evidence/)

## Security Considerations

- Dedicated application identity for ingestion.
- Resource-scoped authorization following least privilege.
- HTTPS-protected telemetry transmission.
- Credentials excluded from application source code.
- Preservation of original and rejected telemetry.
- Synthetic data used throughout the lab.

## Limitations and Future Improvements

- Batch processing rather than continuous telemetry collection.
- Duplicate detection limited to individual processing runs.
- No cross-ingestion deduplication mechanism.
- Exhaustive source-to-destination field reconciliation not implemented.
- Manual Azure infrastructure provisioning.
- Automated alerting and incident response outside the current scope.

Future improvements include automated infrastructure deployment, managed identities where supported, centralized secret management, ingestion retry handling, and continuous security monitoring.

## Project Status

**Technical implementation completed — November 2026.**

This project demonstrates practical competencies in security data engineering, cloud security, identity and access management, telemetry integrity, and SOC investigation workflows.