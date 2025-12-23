# AIOps Assistant

A comprehensive Azure AIOps platform with Next.js frontend and FastAPI backend for monitoring, automation, and intelligent assistance.

## 🚀 Features

- **Next.js Frontend**: Clean, minimal UI with dashboard, configuration, pipeline, monitoring, SRE assistant, and automation pages
- **FastAPI Backend**: Handler-based architecture with business logic separation
- **Real-time Data Ingestion**: Process Azure monitoring events from Event Hub
- **RAG-based AI Assistant**: Intelligent assistance using Azure OpenAI and Cognitive Search
- **SRE Automation**: Automated operations with approval workflows
- **CMDB**: Automated Azure resource discovery and tracking

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Next.js UI   │    │   FastAPI API    │    │  Azure Services │
│   (ui-web/)    │◄──►│  (src/handlers/) │◄──►│                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🛠️ Components

### Frontend (`ui-web/`)
- Next.js 15+ with TypeScript and Tailwind CSS v4
- Pages: Dashboard, Config, Pipeline, Monitoring, SRE Assistant, Automation
- Chart.js for data visualization, Lucide React for icons

### Backend (`src/`)
- **API Server**: FastAPI with routing only (no business logic)
- **Handlers**: Business logic for each domain (config, pipeline, monitoring, SRE, automation)
- **Services**: Data access layer (Azure, PostgreSQL, Storage, EventHub)
- **Background Services**: Data ingestion, CMDB sync, RAG assistant, SRE agent

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- Azure subscription

### Installation

1. **Clone and setup**
   ```bash
   git clone <repository-url>
   cd aiopsassistant
   pip install -r requirements.txt
   cd ui-web && npm install
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Azure configurations
   ```

3. **Start applications**
   ```bash
   # Start API server
   ./scripts/start_api.sh
   
   # Start Next.js app (in new terminal)
   ./scripts/start_nextjs.sh
   ```

4. **Access applications**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

## 📖 Key Endpoints

- `GET /api/v1/azure/overview` - Azure account overview
- `GET /api/v1/azure/resources` - List Azure resources
- `POST /api/v1/sre/execute` - Execute SRE operations
- `GET /api/v1/assistant/chat` - Chat with AI assistant
- `POST /api/v1/cmdb/sync` - Trigger CMDB sync

## 🔧 Development

### Project Structure
```
├── ui-web/                     # Next.js frontend
│   ├── pages/                  # Dashboard, config, pipeline, monitoring, SRE, automation
│   └── components/             # Reusable React components
├── src/                        # Python backend
│   ├── api_server.py           # FastAPI server (routing only)
│   ├── handlers/               # Business logic handlers
│   ├── services/               # Data access services
│   └── *.py                    # Background services
└── config/                     # Configuration modules
```

### Development Rules
- **API Server**: Only routing, authentication, HTTP concerns
- **Handlers**: All business logic implementation
- **Services**: Data access and Azure SDK operations
- **Clean Separation**: No business logic in API server

## � Deployment

```bash
# Build frontend
cd ui-web && npm run build

# Deploy to Azure App Service
az webapp deployment source config-zip \
  --resource-group your-rg \
  --name your-webapp \
  --src deployment.zip
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Follow handler-based architecture patterns
4. Keep API server clean (routing only)
5. Submit pull request

---

**Built with ❤️ for Azure AIOps**
