from app.database import SessionLocal
from app.models.document import Document
from app.services.ingestion import extract_text_from_pdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging
from app.models.document_chunk import DocumentChunk
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)
def process_document(document_id: int):
    try:

        db = SessionLocal()
        try:

    # Retrieve document
            document = db.get(Document, document_id)

            if document is None:
                logger.error("Document %s not found.", document_id)
                return

            # copy the contents into a variable
            # # Because after closing the session, we don't want to depend on accessing the SQLAlchemy object's attributes. 
            pdf_bytes = document.content

            #update the status
            document.status = "processing"

            db.commit()
        finally:
            db.close()

    # Phase 2

        content = extract_text_from_pdf(pdf_bytes)
        pages = content["text"]

        #  Split extracted text into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

        chunk_records = []

        for page in pages:

            page_chunks = splitter.split_text(page["text"])

            for chunk in page_chunks:
                chunk_records.append({
                    "content": chunk,
                    "page_number": page["page_number"]
                })

        if not chunk_records:
            raise ValueError("No chunks generated.")

        model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode([chunk["content"] for chunk in chunk_records])

        # Phase 3
        try:
            db_save = SessionLocal()
            document = db_save.get(Document, document_id)

            if document is None:
                logger.error("Document %s not found.", document_id)
                return
            #checking for existing chunks in documents to prevent duplicates
            existing_chunks = db_save.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).all()

            if existing_chunks:
                # bulk delete the old ones
                db_save.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete(synchronize_session=False)

            #  Create DocumentChunk objects
            chunk_objects = [
                DocumentChunk(
                    document_id=document_id,
                    content=chunk["content"],
                    page_number=chunk["page_number"],
                    embeddings=embedding.tolist(),
                )
                for chunk, embedding in zip(chunk_records,embeddings)
            ]


            #  Update document status
            document.status = "ready"

            #  Save chunks
            db_save.add_all(chunk_objects)

            #  Commit chunks and status together
            db_save.commit()

            logger.info(
                "Document %s processed successfully. Generated %s chunks.",
                document_id,
                len(chunk_records)
            )
        except Exception:
            db_save.rollback()
            raise

        finally:
            db_save.close()

    except Exception:
            logger.exception(
            "Document processing failed: %s",
            document_id
        )
            mark_document_failed(document_id)
            raise



def mark_document_failed(document_id: int):

    db_failure = SessionLocal()

    try:
        document = db_failure.get(Document, document_id)

        if document is not None:
            document.status = "failed"
            db_failure.commit()

    except Exception:
        db_failure.rollback()

        logger.exception(
            "Could not mark document %s as failed",
            document_id
        )

    finally:
        db_failure.close()
