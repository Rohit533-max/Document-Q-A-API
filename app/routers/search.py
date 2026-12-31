from fastapi import APIRouter, Depends
from app.services.llm import generate_ans
from app.security import get_current_user
from app.models.user import User
from app.services.llm import generate_ans
from app.services.retrival import get_data
router = APIRouter(
    prefix="/search",
    tags=["Search"]
)

@router.get("/")
def search_documents(query: str, user : User = Depends(get_current_user)):
    chunks = get_data(query,user)
    return {
        "results": [
            {
                "document_id" : chunk.document_id,
                "content":  chunk.content

            }
            for chunk in chunks
        ]
    }   

@router.get("/ask")
def ask_llm(query: str, user : User = Depends(get_current_user)):
    return generate_ans(query, user)
