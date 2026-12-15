from fastapi import APIRouter, Depends, HTTPException, status, UploadFile,File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document_schema import DocumentResponse
from app.security import get_current_user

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
    doc = db.query(Document).filter(Document.owner_id == user.id).first()    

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
    file: UploadFile = File(...),
    title: str = Form(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    # 1. Check file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed."
        )

    # 2. Check MIME type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Please upload a PDF."
        )

    # 3. Read the file
    file_content = await file.read()
    try:
        # 4. Check PDF signature
        if not file_content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PDF file."
            )

        db_doc = Document(
            title=title,
            content=file_content,
            owner_id=user.id
        )

        db.add(db_doc)
        db.commit()
        db.refresh(db_doc)

        return db_doc

    except Exception as e:
        db.rollback()
        print(f"Upload error: {repr(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong while creating this document."
        )

    finally:
        await file.close()
