from sqlalchemy import String, DateTime, ForeignKey, Integer, TEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class ResponseMemory(Base):
    __tablename__ = "ResponseMemory"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    user_message : Mapped[str] = mapped_column(String, nullable=False, default=None)
    ai_message : Mapped[str] = mapped_column(String, nullable=False)
