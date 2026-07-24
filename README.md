# Fersa AI Agent Solution

A production-grade, multi-agent ERP automation solution.

## 📁 Project Layout

- **`backend/`**: FastAPI + specialized AI agents + ChromaDB + Saga patterns.
- **`frontend/`**: React + Vite premium chat assistant.
- **`docs/`**: Project documentation, implementation plans, and reference manuals.

## 🚦 Quick Start

### Step 1: Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 init_app.py
uvicorn api.main:app --reload --port 8000
```

### Step 2: Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

See the individual READMEs in the subfolders for detailed documentation.
