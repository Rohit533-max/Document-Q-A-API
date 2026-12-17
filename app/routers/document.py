from fastapi import APIRouter, Depends, HTTPException, status, UploadFile,File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document_schema import DocumentResponse
from app.security import get_current_user
import logging
from sqlalchemy.exc import SQLAlchemyError
from pypdf import PdfReader
from io import BytesIO
from app.services.document_processor import process_document

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024
router = APIRouter(
    prefix="/document",
    tags=["Document"]
)

@router.get("/",response_model=list[DocumentResponse])
def get_document(db: Session= Depends(get_db), user: User = Depends(get_current_user)):
    try:
        docs = db.query(Document).filter(Document.owner_id == user.id).all()
        return docs
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong while searching this Document."
        )


@router.get("/{id}", response_model=DocumentResponse)
def get_selected_id(id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.query(Document).filter(Document.owner_id == user.id, Document.id == id).first()    

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found."
        )
    return doc


@router.delete("/{id}")
def delete_document(id : int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db_doc = db.query(Document).filter(Document.owner_id == user.id, Document.id == id).first()

    if not db_doc:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Document not found."
        )

    try:
        db.delete(db_doc)
        db.commit()

        return{
            "message": "Document deleted Successfully."
        }
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong."
        )
    
@router.post("/upload", response_model=DocumentResponse)
async def upload_files(
    background_tasks : BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
    user : User = Depends(get_current_user)
):
    try:
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload a PDF."
            )
        title = title.strip()

        if not title:
            raise HTTPException(
                status_code=400,
                detail="Please enter a File Title"
            )

        file_content = await file.read(MAX_FILE_SIZE + 1)

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail= "File is empty"
            )
        elif len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code= 413,

                detail="File size must not exceed 10 MB"
            )

        if not file_content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        #validating pdf structure
        try:
            pdf_reader = PdfReader(BytesIO(file_content),strict=True)

            if pdf_reader.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Encrypted PDFs are not supported"
                )
            page_count = len(pdf_reader.pages)

            if page_count == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Pdf contain no pages"
                )
            elif page_count > 100:
                raise HTTPException(
                    status_code=400,
                    detail="PDF cannot contain more than 100 pages"
                )
        except HTTPException:
            #preserving the orignal HTTP error 
            raise
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Corrupted or invalid PDF file."
            )


        db_doc = Document(
            title = title,
            content = file_content,
            owner_id = user.id,
            status = "pending"
        )

        db.add(db_doc)
        db.commit()
        db.refresh(db_doc)

        # trigger background process
        background_tasks(
            process_document,db_doc.id
        )

        return db_doc

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while uploading document")

        raise HTTPException(
            status_code=500,
            detail="Failed to save document."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while uploading document")

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while uploading the document."
        )

    finally:
        await file.close()