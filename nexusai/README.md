# 🔮 NexusAI — Open Source AI Agent Operating System

<p align="center">
  <strong>从底层到应用层完整构建的 AI 平台</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/node-%3E%3D20-brightgreen" alt="Node">
  <img src="https://img.shields.io/badge/python-3.10+-yellow" alt="Python">
</p>

---

## 📐 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Web Dashboard                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │AgentGraph│ │Workflow  │ │Chat      │ │Monitoring        │   │
│  │Visualizer│ │Builder   │ │Interface │ │Dashboard         │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                      API Gateway Layer                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │REST API  │ │WebSocket │ │Auth      │ │Rate Limiter      │   │
│  │          │ │Server    │ │Middleware│ │                  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                     Core Engine Layer                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │Agent     │ │RAG       │ │Workflow  │ │Inference         │   │
│  │Orchestr. │ │Pipeline  │ │Engine    │ │Engine            │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                    Infrastructure Layer                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │Vector DB │ │Plugin    │ │Memory    │ │Observability     │   │
│  │(HNSW)    │ │System    │ │Manager   │ │(Traces/Metrics)  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 🧩 Packages

| Package | Description | Size |
|---------|-------------|------|
| `@nexusai/vector-db` | Custom vector database with HNSW indexing | Core |
| `@nexusai/agent-core` | Multi-agent orchestration framework | Core |
| `@nexusai/rag-engine` | Enterprise RAG pipeline | Core |
| `@nexusai/plugin-system` | Extensible plugin architecture | Core |
| `@nexusai/inference-engine` | Streaming inference with batching | Core |
| `@nexusai/observability` | Tracing, metrics, logging | Infra |
| `@nexusai/api-server` | REST + WebSocket API gateway | API |
| `@nexusai/web-dashboard` | React real-time dashboard | UI |
| `@nexusai/sdk` | Multi-language client SDK | SDK |
| `@nexusai/workflow-engine` | DAG-based workflow executor | Core |

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start all services
npm run dev

# Open dashboard
open http://localhost:3001
```

## 📖 Documentation

- [Architecture Guide](docs/architecture.md)
- [Vector DB Engine](docs/vector-db.md)
- [Agent Framework](docs/agents.md)
- [RAG Pipeline](docs/rag.md)
- [Plugin System](docs/plugins.md)
- [Workflow Engine](docs/workflows.md)
- [API Reference](docs/api.md)
- [Deployment Guide](docs/deployment.md)

## 📜 License

MIT License — Built with ❤️ by NexusAI Team
