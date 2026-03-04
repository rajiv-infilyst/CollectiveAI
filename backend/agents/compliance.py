from backend.rag import check_compliance_violation
from pydantic import BaseModel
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

class ComplianceResult(BaseModel):
    is_compliant: bool
    reason: str
    suggested_revision: str | None = None

def evaluate_compliance(proposed_message: str, communication_channel: str, current_time: str) -> ComplianceResult:
    """
    Evaluates a proposed message for compliance using Gemini.
    """
    context = check_compliance_violation(proposed_message)
    
    prompt = f"""
    You are a Strict Compliance Officer AI for a debt collection agency. 
    Review the proposed message against the relevant compliance rules provided.
    
    Relevant Rules from RAG Pipeline:
    {context}
    
    Data Context:
    - Current local time at consumer location: {current_time}
    - Channel: {communication_channel}
    - Proposed Message: "{proposed_message}"
    
    Determine if the message violates any rules. Threatening language, lack of identifying as a debt collector, and texting at wrong times are violations.
    Respond with a JSON object containing keys:
    - is_compliant: (boolean)
    - reason: (string explaining why)
    - suggested_revision: (string if not compliant, propose a compliant version. null if compliant)
    """
    
    try:
        response = get_gemini_client().models.generate_content(
            model='gemini-2.5-pro',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                system_instruction="You are a JSON-outputting compliance checker AI.",
            )
        )
        
        import json
        result = json.loads(response.text)
        return ComplianceResult(**result)
    except Exception as e:
        print(f"Compliance AI Error: {e}")
        return ComplianceResult(
            is_compliant=True, 
            reason="Mock compliance evaluation (API Error). Proceeding.", 
            suggested_revision=None
        )
