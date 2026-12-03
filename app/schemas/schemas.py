from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserCreate(BaseModel):
    email : EmailStr
    password : str = Field(...,min_length=8)

# ... means field is important can't be ignored

class UserOut(BaseModel):
    id : int
    email : EmailStr

    model_config = ConfigDict(from_attributes=True)
# It tells Pydantic: "You can read data directly from a Python object's attributes, not just from a dictionary."


class Token(BaseModel):
    access_token : str
    token_type : str

