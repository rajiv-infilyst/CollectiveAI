from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine, Base
from backend.models.models import Debtor, Loan, InteractionLog, LoanStatus
from datetime import datetime, timedelta
import random

def seed_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if we already have data
    if db.query(Debtor).first():
        print("Database already seeded.")
        return
        
    print("Seeding database...")
    
    # Create Debtors
    debtors_data = [
        {"name": "Alice Smith", "email": "alice@example.com", "phone": "+1234567890", "risk_score": 0.2},
        {"name": "Bob Jones", "email": "bob@example.com", "phone": "+1987654321", "risk_score": 0.8},
        {"name": "Charlie Brown", "email": "charlie@example.com", "phone": "+1122334455", "risk_score": 0.5},
        {"name": "Diana Ross", "email": "diana@example.com", "phone": "+1555666777", "risk_score": 0.9},
        {"name": "Evan Wright", "email": "evan@example.com", "phone": "+1999888777", "risk_score": 0.3},
    ]
    
    db_debtors = []
    for d in debtors_data:
        debtor = Debtor(**d)
        db.add(debtor)
        db_debtors.append(debtor)
    
    db.commit()
    
    # Create Loans
    for debtor in db_debtors:
        # 1-2 loans per debtor
        num_loans = random.randint(1, 2)
        for _ in range(num_loans):
            principal = round(random.uniform(500, 5000), 2)
            is_delinquent = random.choice([True, False, True]) # Skewed towards delinquent
            
            status = LoanStatus.DELINQUENT if is_delinquent else LoanStatus.CURRENT
            if debtor.risk_score > 0.7:
                 status = LoanStatus.DEFAULT if random.random() > 0.5 else LoanStatus.DELINQUENT
                 
            loan = Loan(
                debtor_id=debtor.id,
                principal=principal,
                outstanding_balance=round(principal * random.uniform(0.5, 1.0), 2) if status != LoanStatus.CURRENT else principal * random.uniform(0.1, 0.9),
                status=status,
                due_date=datetime.utcnow() - timedelta(days=random.randint(10, 90)) if status != LoanStatus.CURRENT else datetime.utcnow() + timedelta(days=random.randint(5, 30))
            )
            db.add(loan)
            
    db.commit()
    print("Seeding complete.")
    db.close()

if __name__ == "__main__":
    seed_db()
