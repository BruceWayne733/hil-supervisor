from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import HelpRequest, StatusEnum, KnowledgeEntry, Supervisor
from .services.help_requests import resolve_request
from .kb import learn

router = APIRouter(tags=["admin"])

def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()

@router.get("/admin", response_class=HTMLResponse)
def admin_index(request: Request, db: Session = Depends(get_db)):
    pending = db.query(HelpRequest).filter(HelpRequest.status==StatusEnum.PENDING).order_by(HelpRequest.created_at.desc()).all()
    resolved = db.query(HelpRequest).filter(HelpRequest.status==StatusEnum.RESOLVED).order_by(HelpRequest.created_at.desc()).limit(20).all()
    unresolved = db.query(HelpRequest).filter(HelpRequest.status==StatusEnum.UNRESOLVED).order_by(HelpRequest.created_at.desc()).limit(20).all()
    learned = db.query(KnowledgeEntry).order_by(KnowledgeEntry.created_at.desc()).limit(20).all()
    return request.app.state.templates.TemplateResponse("admin_index.html", {
        "request": request, "pending": pending, "resolved": resolved, "unresolved": unresolved, "learned": learned
    })

@router.get("/admin/requests/{rid}", response_class=HTMLResponse)
def request_detail(rid: int, request: Request, db: Session = Depends(get_db)):
    hr = db.query(HelpRequest).get(rid)
    return request.app.state.templates.TemplateResponse("admin_request_detail.html", {"request": request, "hr": hr})

@router.post("/admin/requests/{rid}/answer")
def submit_answer(rid: int, answer: str = Form(...), db: Session = Depends(get_db)):
    sup = db.query(Supervisor).first()
    if not sup:
        sup = Supervisor(name="Alex (Supervisor)", email="alex@example.com")
        db.add(sup); db.commit()
    hr = resolve_request(db, rid, sup.id, answer)
    learn(db, hr.question, answer)
    from .services.notify import text_customer
    text_customer(hr.customer.phone, f"Luma Salon: Thanks for waiting! Here’s the answer: {answer}")
    return RedirectResponse(url="/admin", status_code=303)

@router.get("/kb", response_class=HTMLResponse)
def kb_page(request: Request, db: Session = Depends(get_db)):
    rows = db.query(KnowledgeEntry).order_by(KnowledgeEntry.created_at.desc()).all()
    return request.app.state.templates.TemplateResponse("kb.html", {"request": request, "rows": rows})
