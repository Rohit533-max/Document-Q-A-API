from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user_schemas import UserCreate, UserResponse

from pwdlib import PasswordHash

router = APIRouter(
    prefix="/auth",
    tags=['auth']
)

password_hash = PasswordHash.recommended()

@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db : Session = Depends(get_db)):

    # check whether the email exist 
    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists"
        )
    # Hash the password
    hashed_password = password_hash.hash(user.password)

    #creating the user
    db_user = User(
        name = user.name,
        email = user.email,
        hashed_password = hashed_password
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        return db_user

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong."
        )