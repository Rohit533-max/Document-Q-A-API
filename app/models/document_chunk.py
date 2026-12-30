from sqlalchemy import Column, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from app.database import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(
        Integer,
        ForeignKey("document_table.id", ondelete="CASCADE"),
        nullable=False
    )

    content = Column(Text, nullable=False)

    page_number = Column(Integer,nullable=True)

    embeddings = Column(Vector(384), nullable=True)

    document = relationship(
        "Document",
        back_populates="chunks"
    )