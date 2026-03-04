from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum
from datetime import datetime

from ..database import Base

class LoanStatus(str, enum.Enum):
    CURRENT = "current"
    DELINQUENT = "delinquent"
    DEFAULT = "default"
    RESOLVED = "resolved"

class Debtor(Base):
    __tablename__ = "debtors"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)
    risk_score = Column(Float, default=0.5) # 0 to 1, higher is riskier
    
    loans = relationship("Loan", back_populates="debtor", cascade="all, delete-orphan")

class Loan(Base):
    __tablename__ = "loans"
    
    id = Column(Integer, primary_key=True, index=True)
    debtor_id = Column(Integer, ForeignKey("debtors.id"))
    principal = Column(Float)
    outstanding_balance = Column(Float)
    status = Column(SAEnum(LoanStatus), default=LoanStatus.DELINQUENT)
    due_date = Column(DateTime)
    
    debtor = relationship("Debtor", back_populates="loans")
    interactions = relationship("InteractionLog", back_populates="loan", cascade="all, delete-orphan")

class InteractionLog(Base):
    __tablename__ = "interaction_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"))
    agent_type = Column(String) # orchestrator, negotiator, compliance
    message = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    outcome = Column(String, nullable=True)
    
    loan = relationship("Loan", back_populates="interactions")
