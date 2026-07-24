# Fersa AI Backend

This is the backend for the Fersa AI Agent solution, built with FastAPI and Ollama. It handles intent routing, entity resolution, and ERP stock reservation glassmorphism.

## 🏗 Architecture

- **`agents/`**: LLM agents for intent classification (Router) and entity extraction (ReservationAgent).
- **`api/`**: FastAPI endpoints for chat, operation confirmation, and audit logs.
- **`db/`**: Database models (SQLAlchemy) and State File Protocol manager.
- **`knowledge/`**: ChromaDB vector database for fuzzy entity resolution (Customers, Products, Vendors).
- **`mock_data/`**: JSON fixtures simulating the ERP data.
- **`tools/`**: Core logic for Saga patterns, entity resolution, and audit logging.
- **`workflows/`**: Business logic orchestration.

## 🚀 Setup & Execution

### 1. Prerequisites
- Python 3.10+
- Ollama running at `164.52.202.190:11434`

### 2. Environment Setup
From the `backend` directory, create and activate a virtual environment:
```bash
# Create venv
python3 -m venv venv

# Activate venv
source venv/bin/activate
```

### 3. Installation
Install all required backend dependencies:
```bash
pip install -r requirements.txt
```

### 4. Configuration
Create a `.env` file from the example:
```bash
cp .env.example .env
```

### 5. Initialise Data
Run the initialisation script to create the SQLite database and ingest mock data into ChromaDB.
**Important**: Run this from the `backend` directory.
```bash
python3 init_app.py
```

### 6. Run the Server
Start the FastAPI development server:
```bash
uvicorn api.main:app --reload --port 8000
```

## 🔐 Key Features
- **Saga Pattern**: Robust release-and-reassign logic with automated compensation.
- **State File Protocol**: Persistent transaction tracking across chat turns.
- **Audit Logs**: Full traceability of every ERP write operation.
