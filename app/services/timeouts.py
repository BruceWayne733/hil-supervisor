from datetime import datetime
from sqlalchemy.orm import Session
from ..models import HelpRequest, StatusEnum
from .notify import text_customer, webhook

def sweep_timeouts(db: Session):
    now = datetime.utcnow()
    q = db.query(HelpRequest).filter(
        HelpRequest.status==StatusEnum.PENDING,
        HelpRequest.timeout_at <= now
    ).all()
    for hr in q:
        hr.status = StatusEnum.UNRESOLVED
        db.commit()
        text_customer(hr.customer.phone, "Sorry—couldn’t reach a supervisor in time. We’ll follow up ASAP.")
        webhook("help_request.timeout", {"id": hr.id})
