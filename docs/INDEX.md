# 📚 LuminaLib Documentation Index

Welcome to LuminaLib documentation. This guide helps you understand, deploy, and maintain the project.

## 📖 Documentation Structure

### **Getting Started**
- [README.md](../README.md) - Project overview, quick start, and troubleshooting
- [QUICKSTART.md](./QUICKSTART.md) - Step-by-step setup guide for developers

### **Architecture & Design**
- [ARCHITECTURE.md](./ARCHITECTURE.md) - System architecture and design philosophy
- [MASTER_SPEC.md](./MASTER_SPEC.md) - Detailed technical specifications and contracts
- [DATABASE.md](./DATABASE.md) - Database configuration, persistence, and operations

### **Docker & Deployment**
- [DOCKER_GUIDE.md](../DOCKER_GUIDE.md) - Multi-stage build, dev/prod images, and CLI commands
- [DEPLOYMENT.md](./DEPLOYMENT.md) - Production deployment guide
- [HANDOVER.md](../HANDOVER.md) - Operational checklist and maintenance tasks

### **API & Integration**
- [API_REFERENCE.md](./API_REFERENCE.md) - Complete API endpoint documentation
- [CONTRACTS.md](../backend/docs/CONTRACTS.md) - Interface contracts and standards
- [SERVICES.md](../frontend/docs/SERVICES.md) - Frontend service layer documentation

### **Operations & Troubleshooting**
- [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) - Common issues and solutions

### **Development**
- [Backend Setup](../backend/README.md) - Backend development guide
- [Frontend Setup](../frontend/README.md) - Frontend development guide

---

## 🎯 Quick Navigation by Use Case

### **I want to...**

**🚀 Get started quickly**
→ Start with [QUICKSTART.md](./QUICKSTART.md)

**🏗️ Understand the architecture**
→ Read [ARCHITECTURE.md](./ARCHITECTURE.md) then [MASTER_SPEC.md](./MASTER_SPEC.md)

**💾 Learn about the database**
→ Read [DATABASE.md](./DATABASE.md)

**🔌 Integrate with APIs**
→ Read [API_REFERENCE.md](./API_REFERENCE.md)

**🐛 Troubleshoot an issue**
→ Read [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

**🚢 Deploy to production**
→ Read [DEPLOYMENT.md](./DEPLOYMENT.md)

**� Understand Docker & multi-stage builds**
→ Read [DOCKER_GUIDE.md](../DOCKER_GUIDE.md)

**🛠️ Set up development environment**
→ Read backend [README](../backend) or frontend [README](../frontend) then [DOCKER_GUIDE.md](../DOCKER_GUIDE.md)

**📋 Maintain the system**
→ Read [HANDOVER.md](../HANDOVER.md)

---

## 📊 Project Overview

**LuminaLib** is an AI-powered semantic library that moves beyond keyword searching.

### Key Features
- 🔍 **Semantic Search** - Find books by concepts, themes, and emotions
- 🧠 **AI Intelligence** - Uses Llama 3 for understanding content
- 📈 **Emotional Analysis** - Sentiment visualization per book
- 🗄️ **Vector Database** - PostgreSQL + pgvector for embeddings
- 🎨 **Modern UI** - Next.js + Tailwind CSS interface

### Tech Stack
| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 14, React 19, TypeScript, Tailwind CSS |
| **Backend** | Python 3.11, FastAPI, SQLAlchemy |
| **AI/ML** | Hugging Face, Llama 3, Sentence Transformers |
| **Database** | PostgreSQL 16, pgvector extension |
| **DevOps** | Docker, Docker Compose |

---

## 🔗 Cross-References

### File Map
```
luminalib/
├── README.md                      # Main project readme
├── DOCKER_GUIDE.md                # Docker multi-stage builds & CLI
├── HANDOVER.md                    # Operations & maintenance
├── docs/
│   ├── INDEX.md                   # (This file)
    ├── ARCHITECTURE.md            # Architecture overview
│   ├── QUICKSTART.md              # Setup guide
│   ├── DOCKER_GUIDE.md            # Docker reference
    ├── database.md                # Database guide
│   ├── API_REFERENCE.md           # API documentation
│   ├── DEPLOYMENT.md              # Production deployment
│   ├── TROUBLESHOOTING.md         # Issues & solutions
│   └── CONTRIBUTING.md            # Contribution guide
├── backend/
│   ├── README.md                  # Backend setup
│   └── docs/
│       └── CONTRACTS.md           # API contracts
├── frontend/
│   ├── README.md                  # Frontend setup
│   └── docs/
│       └── SERVICES.md            # Service layer
└── docker-compose.yml             # Orchestration
```

---

## ⚡ Command Reference

```bash
# Development
./run.sh dev              # Start dev environment
./run.sh seed             # Populate database
./run.sh status           # Check container status

# Production
./run.sh prod             # Start production stack
./run.sh stop             # Stop all containers

# Database
docker exec -it lumina_db psql -U postgres -d lumina_db

# Logs
docker compose logs api   # Backend logs
docker compose logs web   # Frontend logs
docker compose logs db    # Database logs
```

---

## 🤝 Support

For issues or questions:
1. Check [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
2. Review relevant section in this index
3. Consult specific module documentation
4. Open an issue with logs and environment details

---

**Last Updated:** February 16, 2026
