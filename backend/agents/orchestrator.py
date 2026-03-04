from backend.agents.negotiator import draft_negotiation_message
from backend.agents.compliance import evaluate_compliance
from backend.models.models import Debtor, Loan, InteractionLog, LoanStatus
from sqlalchemy.orm import Session
from datetime import datetime

class OrchestratorAgent:
    def __init__(self, db: Session):
        self.db = db
    
    def _log_interaction(self, loan_id: int, agent_type: str, message: str, outcome: str):
        log = InteractionLog(
            loan_id=loan_id,
            agent_type=agent_type,
            message=message,
            outcome=outcome
        )
        self.db.add(log)
        self.db.commit()

    def process_delinquent_account(self, debtor_id: int, loan_id: int):
        """
        Main workflow orchestrator for a single account.
        1. Checks history.
        2. Negotiator AI drafts a message.
        3. Compliance AI checks it against RAG.
        4. If compliant, logs & sends (mocked).
        5. If non-compliant, uses the suggested revision.
        """
        debtor = self.db.query(Debtor).filter(Debtor.id == debtor_id).first()
        loan = self.db.query(Loan).filter(Loan.id == loan_id).first()
        
        if not debtor or not loan or loan.status == LoanStatus.CURRENT:
            return {"status": "skipped", "reason": "Not found or current"}
        
        # Get history
        logs = self.db.query(InteractionLog).filter(InteractionLog.loan_id == loan.id).all()
        history = [f"[{l.timestamp}] {l.agent_type}: {l.message} (Outcome: {l.outcome})" for l in logs]
        
        # 1. Draft Message
        draft = draft_negotiation_message(debtor, loan, history)
        self._log_interaction(loan.id, "Negotiator", f"Drafted: {draft}", "Pending Compliance")
        
        # 2. Check Compliance
        current_time_str = datetime.now().strftime("%I:%M %p")
        compliance_check = evaluate_compliance(draft, "SMS", current_time_str)
        
        # 3. Decision
        final_message = draft
        if not compliance_check.is_compliant:
            self._log_interaction(
                loan.id, 
                "Compliance", 
                f"Blocked: {compliance_check.reason}", 
                "Rejected"
            )
            final_message = compliance_check.suggested_revision or f"This is a communication from a debt collector. Please contact us regarding your account of ${loan.outstanding_balance}."
        else:
             self._log_interaction(
                loan.id, 
                "Compliance", 
                "Message approved by RAG.", 
                "Approved"
            )
             
        # 4. Final outcome (Mocking the send)
        self._log_interaction(loan.id, "System", f"Sent SMS: {final_message}", "Delivered")
        
        return {
            "status": "processed",
            "debtor": debtor.name,
            "final_message": final_message,
            "compliance_result": compliance_check.dict()
        }
