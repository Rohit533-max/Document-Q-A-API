from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, LargeBinary
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func
class Document(Base):
    __tablename__ = "document_table"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable= False)
    content = Column(LargeBinary, nullable= False)
    created_at = Column(DateTime(timezone=True), server_default= func.now(), nullable=False)
    status = Column(String, nullable=False)

    owner_id = Column(Integer, ForeignKey("user_table.id"), nullable=False)
    owner = relationship("User", back_populates="documents")
    chunks = relationship(
    "DocumentChunk",
    back_populates="document",
    cascade="all, delete-orphan"
)