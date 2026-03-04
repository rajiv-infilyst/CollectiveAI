import chromadb
from chromadb.config import Settings
import os

# Create Chroma client
chroma_client = chromadb.PersistentClient(path="./chroma_data")

def get_compliance_collection():
    collection = chroma_client.get_or_create_collection(name="compliance_rules")
    return collection

def seed_compliance_rules():
    collection = get_compliance_collection()
    
    # If already seeded, skip
    if collection.count() > 0:
        print("Compliance rules already seeded.")
        return
        
    rules = [
        "FDCPA Rule 1: A debt collector may not communicate with a consumer in connection with the collection of any debt at any unusual time or place or a time or place known or which should be known to be inconvenient to the consumer. In the absence of knowledge of circumstances to the contrary, a debt collector shall assume that the convenient time for communicating with a consumer is after 8 o'clock antemeridian and before 9 o'clock postmeridian, local time at the consumer's location.",
        "FDCPA Rule 2: A debt collector may not communicate with a consumer in connection with the collection of any debt if the debt collector knows the consumer is represented by an attorney with respect to such debt.",
        "FDCPA Rule 3: A debt collector may not communicate with a consumer in connection with the collection of any debt at the consumer's place of employment if the debt collector knows or has reason to know that the consumer's employer prohibits the consumer from receiving such communication.",
        "FDCPA Rule 4: A debt collector may not engage in any conduct the natural consequence of which is to harass, oppress, or abuse any person in connection with the collection of a debt.",
        "FDCPA Rule 5: A debt collector may not use any false, deceptive, or misleading representation or means in connection with the collection of any debt.",
        "FDCPA Rule 6: A debt collector must always provide identifying information, stating they are a debt collector and that any information obtained will be used for that purpose.",
        "CFPB Guideline: Do not threaten legal action if you do not actually intend to take it or if such action is illegal.",
        "Internal Policy A: Initial settlement offers should not exceed a 30% discount on the principal balance without manager approval.",
        "Internal Policy B: Payment plans can be extended up to 12 months for balances under $2000, and up to 24 months for balances over $2000."
    ]
    
    ids = [f"rule_{i}" for i in range(len(rules))]
    metadatas = [{"source": "FDCPA" if "FDCPA" in r else "Internal Policy" if "Internal Policy" in r else "CFPB"} for r in rules]
    
    collection.add(
        documents=rules,
        metadatas=metadatas,
        ids=ids
    )
    print(f"Seeded {len(rules)} compliance rules.")

def check_compliance_violation(proposed_message: str):
    """
    Looks up relevant rules for a proposed message.
    The compliance agent will use this context to make a final decision.
    """
    collection = get_compliance_collection()
    results = collection.query(
        query_texts=[proposed_message],
        n_results=3
    )
    
    context = ""
    if results['documents']:
        context = "\n".join(results['documents'][0])
        
    return context

if __name__ == "__main__":
    seed_compliance_rules()
