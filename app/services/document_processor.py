from app.database import SessionLocal
from app.models.document import Document
from app.services.ingestion import extract_text_from_pdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging
from app.models.document_chunk import DocumentChunk

logger = logging.getLogger(__name__)
def process_document(document_id: int):

    db = SessionLocal()

    # Retrieve document
    document = db.get(Document, document_id)

    if document is None:
        logger.error("Document %s not found.", document_id)
        return

    # copy the contents into a variable
    # # Because after closing the session, we don't want to depend on accessing the SQLAlchemy object's attributes. 
    pdf_bytes = document.content

    db.close()

    # Phase 2

        # processing status
    document.status = "processing"

    #  Extract text from PDF
    content = extract_text_from_pdf(document.content)

    if not content or not content.strip():
        raise ValueError("No extractable text found in document.")

    #  Split extracted text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(content)

    if not chunks:
        raise ValueError("No chunks generated.")
    # Phase 3

    db = SessionLocal()
    try:
        document = db.get(Document, document_id)
        #checking for existing chunks in documents to prevent duplicates
        existing_chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).all()

        if existing_chunks:
            # bulk delete the old ones
            db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete(synchronize_session=False)

        #  Create DocumentChunk objects
        chunk_objects = [
            DocumentChunk(
                document_id=document_id,
                content=chunk
            )
            for chunk in chunks
        ]


        #  Update document status
        document.status = "ready"

        #  Save chunks
        db.add_all(chunk_objects)

        #  Commit chunks and status together
        db.commit()

        logger.info(
            "Document %s processed successfully. Generated %s chunks.",
            document_id,
            len(chunks)
        )

    except Exception:
        #Roll back failed transaction
        db.rollback()

        logger.exception(
            "Document processing failed: %s",
            document_id
        )

        # Retrieve document again
        try:
            document = db.get(Document, document_id)

            if document is not None:
                document.status = "failed"
                db.commit()

        except Exception:
            db.rollback()
            logger.exception(
                "Could not update document status to failed: %s",
                document_id
            )

    finally:
        db.close()