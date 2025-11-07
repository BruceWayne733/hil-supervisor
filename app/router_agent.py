from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .db import SessionLocal
from .agent import ask

router = APIRouter(prefix="/agent", tags=["agent"])

class AskBody(BaseModel):
    customer_name: str
    customer_phone: str
    question: str

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.post("/ask")
def agent_ask(body: AskBody, db: Session = Depends(get_db)):
    return ask(db, body.customer_name, body.customer_phone, body.question)
