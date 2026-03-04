from backend.models.models import Debtor, Loan
from google import genai
from google.genai import types
import os

# Client will be initialized locally when needed
client = None

def get_gemini_client():
    global client
    if client is None:
        client = genai.Client()
    return client

def draft_negotiation_message(debtor: Debtor, loan: Loan, history: list[str]) -> str:
    """
    Generates a negotiation message strategy.
    """
    prompt = f"""
    You are an empathetic yet firm Negotiator AI for a debt collection agency.
    Your goal is to recover standard loans. 
    
    Debtor Name: {debtor.name}
    Risk Score: {debtor.risk_score} (0 is safe, 1 is high risk)
    Outstanding Balance: ${loan.outstanding_balance}
    Principal: ${loan.principal}
    Status: {loan.status.value}
    
    Previous Interactions: 
    {history}
    
    Draft a short, firm, but professional text message (SMS limit) demanding payment or offering a reasonable settlement plan based on their risk score. Return ONLY the text message content.
    """
    
    try:
        response = get_gemini_client().models.generate_content(
            model='gemini-2.5-pro',
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        print(f"Negotiator AI Error: {e}")
        return f"Hi {debtor.name}, your account balance is ${loan.outstanding_balance}. Please contact us to resolve this debt immediately."
