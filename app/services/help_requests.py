from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from .notify import text_supervisor, webhook
from ..models import HelpRequest, Customer, StatusEnum, Supervisor

TIMEOUT_MINUTES = 10

def get_or_create_customer(db: Session, name: str, phone: str):
    c = db.query(Customer).filter(Customer.phone==phone).first()
    if c: return c
    c = Customer(name=name, phone=phone)
    db.add(c); db.commit(); db.refresh(c)
    return c

def create_help_request(db: Session, customer: Customer, question: str):
    hr = HelpRequest(
        customer_id=customer.id,
        question=question,
        status=StatusEnum.PENDING,
        timeout_at=datetime.utcnow()+timedelta(minutes=TIMEOUT_MINUTES)
    )
    db.add(hr); db.commit(); db.refresh(hr)
    text_supervisor(question)
    webhook("help_request.created", {"id": hr.id, "question": question, "customer": customer.phone})
    return hr

def resolve_request(db: Session, hr_id: int, supervisor_id: int, answer: str):
    hr = db.query(HelpRequest).get(hr_id)
    hr.status = StatusEnum.RESOLVED
    hr.supervisor_id = supervisor_id
    hr.resolved_answer = answer
    db.commit(); db.refresh(hr)
    webhook("help_request.resolved", {"id": hr.id})
    return hr
