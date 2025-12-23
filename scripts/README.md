# AIOps Assistant Scripts

Convenient startup scripts for the AIOps Assistant platform.

##  Application Startup Scripts

### `start_api.sh`
Starts the FastAPI server only.
```bash
./scripts/start_api.sh
```
- **Use case**: Development, web interface access, REST API only
- **Access**: http://localhost:8000/docs for API documentation

### `start_all.sh`
Starts the complete AIOps platform with all services.
```bash
./scripts/start_all.sh
```
- **Use case**: Production deployment, full platform functionality
- **Includes**: API server + background data ingestion + automated tasks

### `start_ingestion.sh`
Starts only the data ingestion service.
```bash
./scripts/start_ingestion.sh
```
- **Use case**: Dedicated data processing worker
- **Requires**: Event Hub configuration (`EVENTHUB_CONNECTION_STRING`)

## 🔧 Management Scripts

### `setup_dev.sh`
Development environment setup.
```bash
./scripts/setup_dev.sh
```
- **Creates**: UV virtual environment
- **Installs**: All dependencies from requirements.txt
- **Configures**: Environment file (.env) from template

### `test_components.sh`
Tests all AIOps components.
```bash
./scripts/test_components.sh
```
- **Tests**: Azure connectivity, RAG assistant, SRE agent
- **Validates**: All service configurations

### `run_cmdb_sync.sh`
Azure resource discovery and CMDB synchronization.
```bash
./scripts/run_cmdb_sync.sh
```
- **Requires**: PostgreSQL configuration
- **Discovers**: All Azure resources across subscriptions

## ⚙️ Configuration Requirements

### Core (All Scripts)
- `AZURE_SUBSCRIPTION_ID` - Required for Azure authentication

### API Server (`start_api.sh`, `start_all.sh`)
- `API_HOST` - Server host (default: 0.0.0.0)
- `API_PORT` - Server port (default: 8000)
- `API_LOG_LEVEL` - Logging level (default: info)

### Data Ingestion (`start_ingestion.sh`, `start_all.sh`)
- `EVENTHUB_CONNECTION_STRING` - Azure Event Hub connection
- `AZURE_STORAGE_CONNECTION_STRING` - Blob storage for processed data

### CMDB Sync (`run_cmdb_sync.sh`)
- `POSTGRES_HOST` - PostgreSQL server host
- `POSTGRES_USERNAME` - Database username
- `POSTGRES_PASSWORD` - Database password