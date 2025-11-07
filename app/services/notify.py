import json
from datetime import datetime

def text_supervisor(question: str):
    print(f"[notify→supervisor {datetime.utcnow().isoformat()}] Hey, I need help answering: '{question}'")

def text_customer(phone: str, body: str):
    print(f"[notify→customer {datetime.utcnow().isoformat()}] to {phone}: {body}")

def webhook(event_type: str, payload: dict):
    print(f"[webhook:{event_type}] {json.dumps(payload)}")
