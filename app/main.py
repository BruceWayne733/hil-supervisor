from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .db import Base, engine, SessionLocal
from .models import KnowledgeEntry, SourceEnum
from . import router_agent, router_admin, router_webhooks
from .deps import templates, start_scheduler

app = FastAPI(title="Human-in-the-Loop Supervisor")
app.include_router(router_agent.router)
app.include_router(router_admin.router)
app.include_router(router_webhooks.router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.state.templates = templates

Base.metadata.create_all(bind=engine)

# Seed demo KB
def seed():
    db = SessionLocal()
    try:
        if not db.query(KnowledgeEntry).first():
            db.add_all([
                KnowledgeEntry(question_pattern="What are your hours?", answer="We’re open Mon–Sat 10am–7pm, Sun 11am–5pm.", source=SourceEnum.SEEDED),
                KnowledgeEntry(question_pattern="How much is a haircut?", answer="A standard haircut is $50.", source=SourceEnum.SEEDED),
                KnowledgeEntry(question_pattern="Cancellation policy", answer="Free up to 24h prior; otherwise 50% fee.", source=SourceEnum.SEEDED),
            ])
            db.commit()
    finally:
        db.close()
seed()

@app.on_event("startup")
def _startup():
    start_scheduler(app)
