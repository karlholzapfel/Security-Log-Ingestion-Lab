import json
import os
from azure.identity import ClientSecretCredential
from azure.monitor.ingestion import LogsIngestionClient
from azure.core.exceptions import AzureError

# Configure application authentication
credential = ClientSecretCredential(
    tenant_id=os.environ["AZURE_TENANT_ID"],
    client_id=os.environ["AZURE_CLIENT_ID"],
    client_secret=os.environ["AZURE_CLIENT_SECRET"]
)

# Configure ingestion destination
endpoint = os.environ["AZURE_DCE_ENDPOINT"]
rule_id = os.environ["AZURE_DCR_IMMUTABLE_ID"]
stream_name = os.environ["AZURE_DCR_STREAM"]

# Initialize ingestion client
client = LogsIngestionClient(
    endpoint=endpoint,
    credential=credential
)

# Load normalized telemetry
events = []

with open(
    "sample-data/processed/normalized-events.ndjson",
    "r",
    encoding="utf-8"
) as file:
    for line in file:
        events.append(json.loads(line))

# Submit telemetry to Azure
try:
    print(f"Submitting {len(events)} records to Azure...")

    client.upload(
        rule_id=rule_id,
        stream_name=stream_name,
        logs=events
    )

    print("Ingestion request completed successfully.")
    print(f"Records submitted: {len(events)}")

except AzureError as error:
    print(f"Azure ingestion failed: {error}")
    raise SystemExit(1)