from fastapi import APIRouter, Depends,HTTPException
from app.services.retrival import get_data
from app.security import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)

@router.get("/")
def search_documents(query: str, user : User = Depends(get_current_user)):
    chunks = get_data(query, user)

    return {
        "results":[
            {
                "document_id" : chunk.document_id,
                "content" : chunk.content
            }
            for chunk in chunks
        ]
    }

