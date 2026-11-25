# Azure Security Telemetry Ingestion

## 1. Overview

The `Azure ingestion infrastructure` provides a centralized destination for validated and normalized security telemetry. A `Python ingestion client` authenticates using a dedicated `Microsoft Entra` application identity and submits records through the `Azure Monitor Logs Ingestion API`.

## 2. Azure Infrastructure

| Resource | Name |
|---|---|
| Resource group | `rg-security-log-lab` |
| Log Analytics workspace | `law-security-log-lab` |
| Custom table | `SecurityTelemetry_CL` |
| Data Collection Endpoint | `dce-security-log-lab` |
| Data Collection Rule | `dcr-security-log-lab` |
| Entra application | `app-security-log-ingestion` |

All regional infrastructure is deployed in East US. The custom table uses the Analytics plan with 30-day retention.

## 3. Authentication and Authorization

The ingestion client uses Microsoft Entra ID application authentication through the `Azure Identity SDK`.

The application's service principal is assigned the `Monitoring Metrics Publisher` role at the `Data Collection Rule` resource scope. This limits its authorization to the required ingestion resource rather than granting broader subscription-level permissions.

Authentication credentials and environment-specific configuration are supplied through temporary environment variables and are excluded from source control.

## 4. Ingestion Configuration

The Data Collection Rule defines a 15-column input schema and routes incoming telemetry to the custom Log Analytics table.

- Input stream: `Custom-SecurityTelemetry_CL`
- Transformation: `source`
- Destination: `SecurityTelemetry_CL`
- Transport: HTTPS

The Python ingestion client reads normalized NDJSON records and submits them using the Azure Monitor Ingestion SDK.

## 5. Troubleshooting

| Issue | Resolution |
|---|---|
| Unregistered Microsoft.Insights provider | Registered the required resource provider |
| DNS resolution failure | Corrected the ingestion endpoint hostname |
| Ingestion authorization failure | Verified and established the required DCR-scoped RBAC assignment |

Authorization issues were resolved without expanding the application's permission scope.

## 6. Ingestion Verification

The ingestion client successfully submitted 100 normalized security records. Preliminary KQL verification confirmed the following results:

| Metric | Expected | Actual |
|---|---:|---:|
| Total records | 100 | 100 |
| Authentication events | 40 | 40 |
| Network events | 35 | 35 |
| Endpoint events | 25 | 25 |
| Duplicate event identifiers | 0 | 0 |

## 7. Security Considerations and Limitations

- Application authentication uses a dedicated service principal.
- Authorization follows the principle of least privilege.
- Credentials are not hardcoded or committed to source control.
- Telemetry is transmitted over `HTTPS`.
- Repeated ingestion executions can introduce duplicate records.
- Temporary client secrets require secure handling and revocation.
- Individual record reconciliation and timestamp preservation verification remain outstanding.

## 8. Implementation Status

**November 25, 2026 — Azure ingestion infrastructure deployed, application authentication configured, telemetry submitted, and preliminary ingestion verification passed.**