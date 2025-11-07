from sqlalchemy.orm import Session
from rapidfuzz import fuzz, process
from .models import KnowledgeEntry, SourceEnum

THRESHOLD = 82  # tune for demo

def search_kb(db: Session, question: str):
    rows = db.query(KnowledgeEntry).all()
    choices = [(r.question_pattern, r) for r in rows]
    if not choices:
        return None, 0
    best = process.extractOne(
        question, [c[0] for c in choices],
        scorer=fuzz.token_set_ratio
    )
    if not best:
        return None, 0
    score, idx = best[1], best[2]
    entry = choices[idx][1]
    return entry, score

def learn(db: Session, question: str, answer: str):
    row = KnowledgeEntry(question_pattern=question.strip(), answer=answer.strip(), source=SourceEnum.LEARNED)
    db.add(row); db.commit()
    return row
