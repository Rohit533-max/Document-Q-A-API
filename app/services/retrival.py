from sentence_transformers import SentenceTransformer
from app.database import SessionLocal
from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.models.user import User
from sqlalchemy.orm import joinedload

# Load model once
model = SentenceTransformer("all-MiniLM-L6-v2")


def get_data(
    query: str,
    user : User
):
    query_vector = model.encode(query).tolist()

    db = SessionLocal()

    try:
        results = (
            db.query(DocumentChunk).options(joinedload(DocumentChunk.document))
            .join(Document)
            .filter(
                Document.owner_id == user.id,
                DocumentChunk.embeddings.is_not(None)
            )
            .order_by(
                DocumentChunk.embeddings.cosine_distance(query_vector)
            )
            .limit(5)
            .all()
        )

        return results

    finally:
        db.close()