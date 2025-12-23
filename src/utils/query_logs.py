from azure.identity import DefaultAzureCredential
from azure.monitor.query import LogsQueryClient
import os

workspace_id = os.environ.get("LOG_WORKSPACE_ID")
if not workspace_id:
    raise SystemExit("LOG_WORKSPACE_ID env var required")

credential = DefaultAzureCredential()
client = LogsQueryClient(credential)

query = """
union isfuzzy=true
    (AppServiceAppLogs | project TimeGenerated, Resource, Category="AppService", Message),
    (AzureDiagnostics | project TimeGenerated, Resource, Category, Message=ResultDescription)
| sort by TimeGenerated desc
| take 20
"""

response = client.query_workspace(workspace_id, query)

if response.status == "Success":
    for table in response.tables:
        print("Columns:", [c.name for c in table.columns])
        for row in table.rows:
            print(row)
else:
    print("Query failed:", response.error)
