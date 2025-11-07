from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from .db import SessionLocal
from .services.timeouts import sweep_timeouts

templates = Jinja2Templates(directory="app/templates")

def start_scheduler(app):
    scheduler = BackgroundScheduler()
    def job():
        db: Session = SessionLocal()
        try: sweep_timeouts(db)
        finally: db.close()
    scheduler.add_job(job, "interval", seconds=60, id="timeouts")
    scheduler.start()
    app.state.scheduler = scheduler
