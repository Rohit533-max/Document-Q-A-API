from sqlalchemy import Column, Integer, String
from app.database import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "user_table"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable= False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    documents = relationship(
        "Document",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    queries = relationship(
        "Query",
        back_populates="user",
        cascade="all, delete-orphan",
    )
