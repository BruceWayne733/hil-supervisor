from sqlalchemy.orm import Session
from .kb import search_kb
from .services.help_requests import create_help_request, get_or_create_customer
from .services.notify import text_customer

AGENT_SYSTEM_PROMPT = """
You are the AI receptionist for **Luma Salon**.
Business info:
- Location: 123 Orchard Lane
- Hours: Mon–Sat 10am–7pm, Sun 11am–5pm
- Services: Haircut ($50), Color ($120), Keratin ($180), Blowout ($40)
- Cancellation policy: free up to 24h prior; otherwise 50% fee
Answer politely and concisely. If unsure, escalate.
"""

def ask(db: Session, customer_name: str, customer_phone: str, question: str):
    customer = get_or_create_customer(db, customer_name, customer_phone)
    entry, score = search_kb(db, question)
    if entry and score >= 82:
        answer = entry.answer
        text_customer(customer.phone, f"Luma Salon: {answer}")
        return {"answered": True, "answer": answer, "score": score}
    # escalate
    hr = create_help_request(db, customer, question)
    text_customer(customer.phone, "Luma Salon: Let me check with my supervisor and get back to you.")
    return {"answered": False, "help_request_id": hr.id}
