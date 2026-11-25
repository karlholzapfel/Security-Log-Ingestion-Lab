# Security Telemetry Ingestion Architecture

## 1. Architecture Overview

## 1. Architecture Overview

The purpose of this ingestion pipeline is to collect `security event logs`, `parse and validate` their contents, and `normalize the data for analysis` using Kusto Query Language (KQL).

The security telemetry used in this environment consists of `synthetic` authentication, network, and endpoint events stored in `sample-data/security-events.ndjson`.

A Python utility reads the original logs, validates their structure and contents, and produces normalized, ingestion-ready records.

The `Azure Monitor Logs Ingestion API` receives the records through authenticated HTTPS requests. `A Data Collection Rule (DCR)` defines how Azure processes and routes the submitted records into a custom table within the `Log Analytics` workspace.

Once ingested, the security telemetry can be queried and analyzed using KQL to identify suspicious activity, investigate security events, and validate detection results.

## 2. Telemetry Sources

The Northstar Financial Services security telemetry pipeline processes three categories of synthetic security events: authentication, network, and endpoint activity.

### Authentication Telemetry

`Authentication logs` originate from identity management systems and applications requiring user authentication, including `Microsoft Entra ID`, `Microsoft 365`, and enterprise email services.

These records provide visibility into successful and failed authentication attempts, user account activity, and `potentially suspicious sign-in behavior`.

### Network Telemetry

`Network telemetry` originates from `infrastructure and security devices`, including routers, switches, firewalls, and intrusion detection and prevention systems (IDS/IPS).

Depending on the device and configuration, these systems record connection attempts, allowed and denied traffic, network flows, and suspicious activity across network segments.

### Endpoint Telemetry

`Endpoint telemetry` originates from devices such as `workstations`, laptops, tablets, point-of-sale (POS) terminals, and automated teller machines (ATMs).

Where supported, operating system logs and endpoint security agents provide information about process execution, malware detections, suspicious activity, and security alerts.

### Lab Implementation

This project uses `synthetic records` representing these telemetry sources rather than collecting production logs directly. The dataset contains `40 authentication events, 35 network events, and 25 endpoint events`.

## 3. Data Processing

The security telemetry pipeline uses Python to parse, validate, and normalize synthetic event records before submitting them to `Azure Monitor`.

The processing utility is designed to perform the following operations:

1. Read individual event records from the source `NDJSON file`.
2. Validate required fields and their expected data types.
3. Normalize timestamps into a consistent `UTC format`.
4. Identify malformed records and duplicate event identifiers.
5. Separate accepted records from `rejected records`.
6. Produce an ingestion-ready dataset and validation summary.

### Data Integrity and Error Handling

Malformed and duplicate records are not automatically discarded without documentation.

Unexpected records may indicate software defects, configuration problems, data corruption, or potentially suspicious activity. Preserving information about rejected records supports troubleshooting, forensic analysis, and investigation of ingestion failures.

Removing records without maintaining an appropriate audit trail can create gaps in the available evidence and compromise the completeness of security investigations.

The pipeline therefore maintains a distinction between original source data, validated output, and rejected records.

### Retention Considerations

Rejected records and original telemetry should be retained according to appropriate security, privacy, and operational requirements.

Retention periods must balance investigative value against storage costs, sensitive information exposure, and applicable policies.

### Implementation Status

The Python validation and normalization utility is scheduled for implementation and testing on November 24, 2026. The processing behavior described above represents the intended design and has not yet been fully implemented.

## 4. Azure Ingestion

The pipeline is designed to submit validated security telemetry to Azure Monitor using the `Logs Ingestion API`.

The `Python ingestion client` will transmit normalized records through authenticated HTTPS requests. An `Azure Data Collection Rule (DCR)` will define the incoming data stream, applicable transformations, and destination within the Log Analytics workspace.

### Submission and Ingestion Verification

A successful HTTP response confirms that Azure accepted the ingestion request, but does not independently verify that every submitted record has been stored and made available for querying.

To verify successful ingestion, the pipeline will compare the number of source records, validated records, submitted records, and records available in the destination table.

Event identifiers will also be compared to identify missing records that may not be apparent from record counts alone.

### Troubleshooting and Data Integrity

If submitted and stored record counts differ, the investigation will examine:

- Rejected records and validation reports.
- Python processing and submission logs.
- Azure ingestion errors and DCR transformations.
- Ingestion latency and destination query results.

These checks help determine whether discrepancies originate during local processing, transmission, Azure ingestion, or query execution.

### Implementation Status

The Log Analytics workspace has been deployed. The custom table, Data Collection Rule, authentication configuration, and ingestion client are scheduled for implementation on November 25, 2026.

Live ingestion and destination record reconciliation have not yet been performed.

## 5. Storage and Investigation

Validated security telemetry will be stored in a custom table within an Azure Log Analytics workspace.

Security analysts will use Kusto Query Language (KQL) to retrieve, filter, correlate, and investigate authentication, network, and endpoint events.

### Data Verification

Successful ingestion requires more than matching source and destination record counts.

The pipeline will compare individual event identifiers to identify `missing, duplicated, or unexpected records`. Where appropriate, event field comparisons will also be used to verify that records retain their expected contents after normalization and ingestion.

These checks help establish the completeness and integrity of the stored telemetry.

### Security Investigation

KQL queries will support investigations involving:

- Repeated authentication failures followed by a successful sign-in.
- Denied network connections to restricted segments.
- Endpoint security alerts involving suspicious processes or activity.

The results will be compared against the synthetic dataset's documented ground truth to verify that the expected security events can be identified.

### Implementation Status

The Log Analytics workspace is deployed. Custom table configuration, live ingestion, KQL investigation queries, and source-to-destination verification remain pending.

## 6. Security Considerations

The security telemetry pipeline incorporates controls intended to protect event data, authentication credentials, and Azure resources throughout the ingestion process.

### Encryption in Transit

Security event records are transmitted to the `Azure Monitor Logs Ingestion API` over `HTTPS using Transport Layer Security (TLS)`.

This protects the confidentiality and integrity of telemetry during transmission.

### Authentication

The Python ingestion client will use Microsoft Entra ID authentication to obtain an access token for Azure Monitor.

Authentication credentials and access tokens must not be hardcoded into source files or committed to the public GitHub repository.

The lab will use an authenticated local Azure development environment rather than distributing reusable credentials with the application.

### Authorization and Least Privilege

Azure role-based access control (RBAC) will restrict ingestion permissions to authorized identities.

The ingestion identity will receive only the permissions necessary to submit telemetry through the designated Data Collection Rule (DCR).

Permissions to query, modify, or administer Log Analytics resources will be managed separately.

### Telemetry Confidentiality and Integrity

Security logs may contain sensitive information, including account identifiers, network addresses, infrastructure details, and security detections.

Unauthorized access could expose an organization's security posture, while unauthorized modification or deletion could compromise investigations.

The pipeline will preserve original source records, document validation failures, and support verification of submitted and stored events.

### Repository Security

The public repository will contain synthetic security telemetry, source code, configuration examples, and documentation.

`Credentials`, `authentication tokens`, and `sensitive production telemetry` will be excluded from version control.

### Implementation Status

These controls define the intended security design. Azure authentication, RBAC assignments, and secure ingestion will be configured and verified during implementation.

## 7. Implementation Status

**Status as of November 23, 2026**

The initial project environment, synthetic telemetry dataset, and event schema have been prepared. Azure infrastructure required for storing security telemetry has also been provisioned.

### Completed Components

- Initialized the local Git repository and project directory structure.
- Created a JSON schema defining required and optional security event fields.
- Developed a Python event generator.
- Generated 100 synthetic security events covering authentication, network, and endpoint activity.
- Created ground-truth references identifying expected suspicious activity.
- Deployed the Azure resource group `rg-security-log-lab`.
- Deployed the Log Analytics workspace `law-security-log-lab` in East US.
- Established the initial architecture and security design.
- Develop and test Python event validation and normalization.
- Implement rejected-record handling and processing reports.
- Configure Log Analytics workspace.
- Configure a custom Log Analytics table.
- Create and deploy Data Collection Endpoint (DCE).
- Create and configure an Azure Data Collection Rule (DCR).
- Authentication is handlded by application app-security-log-ingestion.
- Implement authenticated ingestion through the Azure Monitor Logs Ingestion API.
- Verify source-to-destination record completeness.

### Pending Implementation

- Develop KQL investigation queries and validate findings against the ground-truth dataset.

### Next Phase

The next development phase focuses on implementing the Python processing utility, preserving rejected records, and producing normalized output suitable for Azure ingestion.