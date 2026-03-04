from fastapi import FastAPI, Depends, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend.database import get_db, Base, engine
from backend.models.models import Debtor, Loan, InteractionLog
from backend.schemas import DebtorWithLoans
from backend.agents.orchestrator import OrchestratorAgent
import asyncio
import json

Base.metadata.create_all(bind=engine)

app = FastAPI(title="RecovaryAI Multi-Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

active_connections: list[WebSocket] = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

async def notify_clients(message: dict):
    for connection in active_connections:
        await connection.send_text(json.dumps(message))

@app.get("/api/debtors", response_model=list[DebtorWithLoans])
def get_debtors(db: Session = Depends(get_db)):
    return db.query(Debtor).all()

@app.get("/api/dashboard_stats")
def get_stats(db: Session = Depends(get_db)):
    total_loans = db.query(Loan).count()
    recovered_loans = db.query(Loan).filter(Loan.status == "resolved").count()
    return {"total_loans": total_loans, "recovered": recovered_loans}

def process_and_notify(debtor_id: int, loan_id: int, db: Session):
    orchestrator = OrchestratorAgent(db)
    result = orchestrator.process_delinquent_account(debtor_id, loan_id)
    # Notify clients
    asyncio.run(notify_clients({"type": "update", "data": result}))

@app.post("/api/process_loan/{debtor_id}/{loan_id}")
def process_loan(debtor_id: int, loan_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    background_tasks.add_task(process_and_notify, debtor_id, loan_id, db)
    return {"message": "Processing started", "debtor_id": debtor_id, "loan_id": loan_id}
