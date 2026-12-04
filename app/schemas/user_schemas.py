from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserResponse(BaseModel):
    id : int
    name: str
    email: EmailStr

    model_config= ConfigDict(from_attributes=True)

class UpdateUser(BaseModel):
    name : str | None = None
    email: EmailStr | None = None

class Token(BaseModel):
    access_token : str
    token_type : str

class Login(BaseModel):
    email : EmailStr
    password : str