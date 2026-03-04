from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from .models.models import LoanStatus

# Debtor Schemas
class DebtorBase(BaseModel):
    name: str
    email: str
    phone: str
    risk_score: float

class DebtorCreate(DebtorBase):
    pass

class Debtor(DebtorBase):
    id: int

    class Config:
        from_attributes = True

# Interaction Schemas
class InteractionLogBase(BaseModel):
    agent_type: str
    message: str
    outcome: Optional[str] = None

class InteractionLogCreate(InteractionLogBase):
    loan_id: int

class InteractionLog(InteractionLogBase):
    id: int
    loan_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

# Loan Schemas
class LoanBase(BaseModel):
    principal: float
    outstanding_balance: float
    status: LoanStatus
    due_date: datetime

class LoanCreate(LoanBase):
    debtor_id: int

class Loan(LoanBase):
    id: int
    debtor_id: int
    interactions: List[InteractionLog] = []
    
    class Config:
        from_attributes = True

class DebtorWithLoans(Debtor):
    loans: List[Loan] = []
