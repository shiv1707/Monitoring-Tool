# AIOps Assistant UI

A minimal Next.js frontend for the AIOps Assistant platform.

## Features

- **Azure Configuration**: Configure service principal credentials
- **Pipeline Management**: Monitor data ingestion pipeline status and logs
- **Monitoring Dashboard**: View alerts, scaling, and cost analysis with predictions
- **SRE Assistant**: Azure alert management with AI-generated Root Cause Analysis
- **Automation**: Create, edit, and execute PowerShell automation scripts

## Setup

1. Install dependencies:
```bash
cd ui-web
npm install
```

2. Start development server:
```bash
npm run dev
```

3. Open http://localhost:3000

## API Integration

The app is configured to proxy API requests to the backend server at `http://localhost:8000`. Make sure the FastAPI server is running.

## Pages

- `/` - Dashboard with navigation to all features
- `/config` - Azure credentials configuration
- `/pipeline` - Pipeline status and management
- `/monitoring` - Monitoring dashboard with alerts, scaling, and cost
- `/sre-assistant` - SRE assistant with RCA generation
- `/automation` - Automation script management

## Tech Stack

- Next.js 14
- React 18
- TypeScript
- Tailwind CSS
- Lucide React Icons