# AIOps Assistant - AI Coding Instructions

## Project Overview
This is a comprehensive Azure AIOps platform that combines monitoring, automation, and intelligent assistance. The system includes a Next.js frontend (`ui-web/`), FastAPI backend (`src/api_server.py`), handler-based API architecture, real-time data ingestion from Event Hubs, resource configuration management, RAG-based AI assistance, and automated SRE operations.

## Architecture Components

### Frontend Application (`ui-web/`)
- Next.js 15+ application with TypeScript and Tailwind CSS v4
- Clean, minimal UI with dashboard, configuration, pipeline, monitoring, SRE assistant, and automation pages
- Pages-based routing with shared layout component
- Chart.js integration for data visualization
- Lucide React icons for consistent UI elements

### FastAPI Backend (`src/api_server.py`)
- Main API server with Azure AD authentication and comprehensive monitoring endpoints
- Handler-based architecture with business logic separated from routing
- Provides REST APIs for dashboard, resource management, health checks, and operations
- Integrates Application Insights for telemetry and monitoring
- Background task support for async operations
- CORS middleware for frontend communication

### Handler Architecture (`src/handlers/`)
- **Separation of Concerns**: API routing in `api_server.py`, business logic in handler files
- `config_handler.py`: Azure configuration and account management
- `pipeline_handler.py`: Data ingestion pipeline management and status
- `monitoring_handler.py`: Resource monitoring and alerts
- `sre_handler.py`: SRE operations and automation workflows
- `automation_handler.py`: Automation script management and execution
- `azure_handler.py`: Azure resource operations and queries
- `data_handler.py`: Data storage and retrieval operations
- `health_handler.py`: System health checks and diagnostics

### Service Layer (`src/services/`)
- `azure_resource_service.py`: Azure Resource Graph API operations
- `postgres_service.py`: PostgreSQL database operations
- `storage_service.py`: Azure Blob Storage operations
- `eventhub_service.py`: Azure Event Hub data processing

### Data Ingestion Pipeline (`src/data_ingestion.py`)
- Event Hub consumer that processes Azure monitoring events (logs, alerts, metrics, operations)
- Stores processed data in separate blob containers with timestamp-based partitioning
- Implements error handling, retry logic, and processing statistics
- Supports real-time and batch processing modes

### CMDB Service (`src/cmdb_cron.py`)
- Automated Azure resource discovery using Resource Graph API
- PostgreSQL-based configuration management database with change tracking
- Scheduled synchronization with comprehensive audit logging
- Resource relationship mapping and history tracking

### RAG Assistant (`src/rag_bot.py`)
- Azure OpenAI-powered assistant with Azure Cognitive Search integration
- Searches through ingested logs, metrics, and knowledge base for contextual responses
- Supports both text and voice queries via Azure Speech Services
- Provides Azure-specific insights and operational recommendations

### SRE Agent (`src/sre_agent.py`)
- Automated Azure operations with validation and approval workflows
- Supports VM management, web app scaling, configuration updates
- Risk assessment and auto-approval for safe operations
- Comprehensive audit logging and operation history

## Key Development Patterns

### Frontend Development (Next.js)
- Uses Next.js 15+ with TypeScript for type safety
- Tailwind CSS v4 with `@tailwindcss/postcss` plugin configuration
- PostCSS configuration in `postcss.config.mjs` with ES modules
- Minimal, clean UI components with separation of concerns
- Layout component pattern for consistent navigation and structure
- Chart.js for data visualization and Lucide React for icons

### Handler-Based API Architecture
- **CRITICAL**: Business logic MUST remain in handler files, NOT in `api_server.py`
- API server should ONLY handle routing, authentication, and HTTP concerns
- Each handler represents a specific domain (config, pipeline, monitoring, SRE, automation)
- Handlers instantiate and use service classes for data operations
- Clean separation between HTTP layer and business logic

### Authentication & Security
- Uses `DefaultAzureCredential` for managed identity authentication
- Environment-based configuration with comprehensive `.env.example`
- JWT-based API authentication with configurable expiration
- Role-based operation validation and approval workflows
- CORS middleware configured for frontend-backend communication

### Azure SDK Integration
- Centralized client management in `config/azure.py`
- Import paths use proper Python module structure (no sys.path manipulation)
- Connection pooling and retry logic for reliability
- Comprehensive error handling with proper logging
- Resource Graph API for efficient resource discovery

### Database Operations
- PostgreSQL with asyncpg for high-performance async operations
- Service classes handle database operations (`postgres_service.py`)
- JSONB fields for flexible configuration storage
- Comprehensive indexing for query performance

### Event Processing
- Event Hub integration with automatic checkpoint management
- Blob storage with intelligent partitioning by type and timestamp
- Async processing with configurable batch sizes and timeouts
- Dead letter handling and error recovery

## Development Workflow

### Local Development Setup
1. **Backend Dependencies**: Install packages from `requirements.txt`
2. **Frontend Dependencies**: Run `npm install` in `ui-web/` directory
3. **Configuration**: Copy `.env.example` to `.env` and configure Azure services
4. **Database**: Initialize PostgreSQL database with automatic table creation
5. **Azure Services**: Ensure Event Hub, Storage Account, and Search Service are configured
6. **Run Backend**: Start with `python src/api_server.py` or use `./scripts/start_api.sh`
7. **Run Frontend**: Start with `npm run dev` in `ui-web/` or use `./scripts/start_nextjs.sh`

### Project Structure
```
├── ui-web/                     # Next.js frontend application
│   ├── pages/                  # Next.js pages (dashboard, config, pipeline, monitoring, SRE, automation)
│   ├── components/             # Reusable React components (Layout, etc.)
│   ├── styles/                 # Tailwind CSS global styles
│   └── package.json            # Frontend dependencies and scripts
├── src/                        # Python backend application
│   ├── api_server.py           # FastAPI server (routing only, NO business logic)
│   ├── handlers/               # Business logic handlers for each domain
│   ├── services/               # Data access layer (Azure, PostgreSQL, Storage, EventHub)
│   ├── models/                 # Pydantic models and data structures
│   ├── utils/                  # Utility functions and helpers
│   ├── data_ingestion.py       # Event Hub consumer service
│   ├── cmdb_cron.py           # Azure resource discovery service
│   ├── rag_bot.py             # RAG assistant implementation
│   └── sre_agent.py           # SRE automation agent
├── config/                     # Configuration modules (azure.py, postgresql.py, etc.)
├── scripts/                    # Deployment and utility scripts
└── .infra/                     # Infrastructure as Code (Terraform)
```

### Service Dependencies
- **Azure Event Hub**: For real-time data ingestion
- **Azure Blob Storage**: For log/metric storage with lifecycle policies
- **PostgreSQL**: For CMDB and operational data
- **Azure Cognitive Search**: For RAG knowledge base
- **Azure OpenAI**: For intelligent assistance
- **Azure Speech Services**: For voice query support

### Background Services
- Data ingestion starts automatically on API server startup (if properly configured)
- CMDB sync can be triggered via API or scheduled externally
- SRE operations support both immediate and queued execution
- All services support graceful shutdown and cleanup

## Critical Implementation Details

### Resource Graph Queries
- Uses KQL-like syntax for efficient multi-subscription resource discovery
- Implements pagination and filtering for large environments
- Comprehensive property extraction including tags, SKUs, and configurations

### Event Hub Processing
- Automatic event type detection based on schema analysis
- Intelligent routing to appropriate storage containers
- Enrichment with processing metadata and timestamps
- Checkpoint management for reliable processing

### SRE Operation Safety
- Multi-layer validation: syntax, resource existence, operation-specific rules
- Risk assessment with automatic approval for safe operations
- Comprehensive audit trail with before/after state capture
- Support for approval workflows and manual intervention

### RAG Implementation
- Semantic search across structured and unstructured data
- Context-aware response generation with source attribution
- Azure-specific prompting for operational insights
- Voice-to-text integration for hands-free operation

## File Organization
- `ui-web/`: Next.js frontend with TypeScript and Tailwind CSS v4
- `src/`: Main Python backend application code with clear separation of concerns
- `src/handlers/`: Business logic handlers (config, pipeline, monitoring, SRE, automation, azure, data, health)
- `src/services/`: Data access services (Azure Resource Graph, PostgreSQL, Storage, Event Hub)
- `config/`: Configuration files and Azure client management
- `.infra/`: Infrastructure as Code (Terraform) for Azure resources
- `scripts/`: Deployment and maintenance scripts (start_api.sh, start_nextjs.sh)

## Production Considerations
- All services designed for horizontal scaling
- Comprehensive monitoring with Application Insights integration
- Environment-specific configuration management
- Azure managed identity for secure authentication
- Structured logging for operational visibility
- Frontend served via CDN with proper caching headers
- API rate limiting and request validation

When extending this project, follow the established patterns for async operations, error handling, and Azure SDK usage. Always use managed identity for authentication and implement proper validation for any new SRE operations.