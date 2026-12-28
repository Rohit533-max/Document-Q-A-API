from sqlalchemy import Column, Integer,ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func

class Query(Base):

    __tablename__ = "query_table"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user_table.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text,nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    user = relationship(
        "User",
        back_populates="queries"
    )