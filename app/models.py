from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from .db import Base

class StatusEnum(str, enum.Enum):
    PENDING="PENDING"; RESOLVED="RESOLVED"; UNRESOLVED="UNRESOLVED"

class SourceEnum(str, enum.Enum):
    SEEDED="SEEDED"; LEARNED="LEARNED"

class Customer(Base):
    __tablename__="customers"
    id=Column(Integer, primary_key=True)
    phone=Column(String, index=True)
    name=Column(String)
    created_at=Column(DateTime, server_default=func.now())

class Supervisor(Base):
    __tablename__="supervisors"
    id=Column(Integer, primary_key=True)
    name=Column(String); email=Column(String)

class HelpRequest(Base):
    __tablename__="help_requests"
    id=Column(Integer, primary_key=True)
    customer_id=Column(Integer, ForeignKey("customers.id"))
    question=Column(Text)
    status=Column(Enum(StatusEnum), index=True, default=StatusEnum.PENDING)
    resolved_answer=Column(Text, nullable=True)
    supervisor_id=Column(Integer, ForeignKey("supervisors.id"), nullable=True)
    created_at=Column(DateTime, server_default=func.now())
    updated_at=Column(DateTime, server_default=func.now(), onupdate=func.now())
    timeout_at=Column(DateTime)

    customer=relationship("Customer")
    supervisor=relationship("Supervisor")

class KnowledgeEntry(Base):
    __tablename__="knowledge"
    id=Column(Integer, primary_key=True)
    question_pattern=Column(Text)   # simple string; could be regex later
    answer=Column(Text)
    source=Column(Enum(SourceEnum), default=SourceEnum.SEEDED)
    created_at=Column(DateTime, server_default=func.now())
    updated_at=Column(DateTime, server_default=func.now(), onupdate=func.now())

class EventLog(Base):
    __tablename__="events"
    id=Column(Integer, primary_key=True)
    type=Column(String, index=True)
    payload_json=Column(Text)
    created_at=Column(DateTime, server_default=func.now())
