# RecovaryAI 🛡️

**RecovaryAI** is an autonomous multi-agent loan recovery automation platform powered by Google Gemini. 

It handles delinquent loan accounts efficiently and empathically by employing a system of AI agents that negotiate with debtors, ensure strict regulatory compliance (via RAG), and report everything back to a premium, real-time dashboard.

## 🌟 Features

- **Autonomous Decision Making**: An Orchestrator AI reviews delinquent accounts and decides the best engagement strategy.
- **Voice / SMS Negotiation Simulation**: A Negotiator AI dynamically drafts personalized, data-driven messages based on the borrower's risk profile to recover funds.
- **Strict Regulatory Compliance (RAG Pipeline)**: A Compliance AI verifies every outgoing message against a vectorized database of compliance laws (e.g., FDCPA, CFPB guidelines) to prevent illegal or harassing outreach.
- **Real-Time UI Visibility**: A stunning Next.js glassmorphic dashboard connects to the backend via WebSockets to show agents "thinking" and acting in real-time.

## 🏗️ Architecture Diagram

```mermaid
graph TD
    subgraph Frontend [Next.js Dashboard]
        UI[Glassmorphic UI]
        WS_Client[WebSocket Client]
    end

    subgraph Backend [FastAPI Server]
        API[REST & WebSocket APIs]
        Orchestrator[Orchestrator Agent]
        Negotiator[Negotiator Agent]
        Compliance[Compliance Agent]
    end

    subgraph Data [Data Layer]
        DB[(SQLite / PostgreSQL Sandbox)]
        RAG[(ChromaDB Vector Store)]
    end

    UI <-->|HTTP/WS| API
    API <--> Orchestrator
    
    Orchestrator -->|Drafts Message| Negotiator
    Negotiator -->|Returns Draft| Orchestrator
    
    Orchestrator -->|Requests Validation| Compliance
    Compliance <-->|Similarity Search| RAG
    Compliance -->|Approves/Revises| Orchestrator
    
    Orchestrator <-->|Reads/Writes Logs| DB
```

## 🚀 Getting Started

### Prerequisites
- Node.js (v18+)
- Python 3.11+
- Gemini API Key

### Setup Instructions

1. **Configure Environment Variables**
   Create a `.env` file in the root directory (or just set it in your terminal) and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_key_here
   ```

2. **Run the Application**
   We have provided a single run script that will boot both the FastAPI backend and Next.js frontend concurrently.
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

3. **View the Dashboard**
   Open your browser to `http://localhost:3000`. You will see the populated demo dataset and can click "Run Agents" to watch the multi-agent system process each loan in real time.

## 📂 Project Structure
- `/backend`: Python FastAPI application containing the Agent logic, SQLAlchemy models, and ChromaDB RAG implementation.
- `/frontend`: Next.js 15 application utilizing Tailwind CSS, Framer Motion, and standard React patterns for a premium dark-mode interface.
