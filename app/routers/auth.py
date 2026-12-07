from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user_schemas import UserCreate, UserResponse, Login, Token
from app.security import create_access_token, get_current_user

from pwdlib import PasswordHash

router = APIRouter(
    prefix="/auth",
    tags=['auth']
)

password_hash = PasswordHash.recommended()

@router.post("/register", response_model=UserResponse, status_code=201)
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

@router.post("/login", response_model=Token)
def login(user: Login , db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    # check weather user exist or not 

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid Email"
        )
    # verify password
    if not password_hash.verify(user.password, existing_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect Password"
        )
    access_token = create_access_token(
        user_id = existing_user.id
    )

    return {
        "access_token" : access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    print("GET ME ROUTE EXECUTED")
    return current_user