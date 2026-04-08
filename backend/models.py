from sqlalchemy import Column, Integer, String, Boolean, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.db import Base

class User(Base):
    __tablename__ = "users"

    id          = Column(Integer, primary_key= True , index=True)
    name        = Column(String, nullable=False)
    email       = Column(String, unique=True, index=True , nullable=False)
    password    = Column(String , nullable=False)
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    expenses = relationship("Expense", back_populates="owner", cascade="all, delete-orphan")


class Expense(Base):
    __tablename__ = "expenses"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer,ForeignKey("users.id"), nullable=False)
    amount      = Column(Float, nullable= False)
    category    = Column(String, nullable=False)
    description = Column(String(200), nullable=True)
    date        = Column(Date, nullable=False)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    
    owner = relationship("User", back_populates="expenses")