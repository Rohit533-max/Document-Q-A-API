from fastapi import FastAPI, Depends
from app.routers.user import router as user_router
from app.routers.document import router as document_router
from app.routers.auth import router as auth_router
from app.routers.search import router as search_router
from app.models.query import Query  # noqa: F401 - register the Query relationship on User

app = FastAPI()

app.include_router(search_router)
app.include_router(user_router)
app.include_router(document_router)
app.include_router(auth_router)

@app.get("/")
def welcome():
    return {
        "message": "Welcome to API"
    }
