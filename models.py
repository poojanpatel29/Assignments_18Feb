from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import Boolean, Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column
from database import Base

# class User(Base):
#     __tablename__ = "users"

#     id = Column(Integer, primary_key=True, index=True)
#     email = Column(String, unique=True, index=True, nullable=False)
#     password = Column(String, nullable=False)
#     otp = Column(Integer , nullable=True)
#     is_verified = Column(Boolean, default=False)
#     is_active = Column(Boolean, default=True)
#     reset_token = Column(String, nullable=True)
#     reset_token_expiry = Column(DateTime(timezone=True), nullable=True)

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    otp: Mapped[int] = mapped_column(nullable=True)
    is_verified: Mapped[bool] = mapped_column(default=False)
    is_active: Mapped[bool] = mapped_column(default=True)
    reset_token: Mapped[str] = mapped_column(nullable=True)
    reset_token_expiry: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=True)