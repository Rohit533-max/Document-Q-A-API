from fastapi import FastAPI, Depends
from app.routers.user import router as user_router
from app.routers.document import router as document_router
from app.routers.auth import router as auth_router
from app.security import get_current_user

app = FastAPI()

app.include_router(user_router)
app.include_router(document_router)
app.include_router(auth_router)

@app.get("/profile")
def get_profile(current_user = Depends(get_current_user)):
    return current_user
