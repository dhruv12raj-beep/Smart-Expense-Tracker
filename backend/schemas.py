from pydantic import BaseModel, EmailStr, ConfigDict, Field

class UserBase(BaseModel):
    name : str
    email : EmailStr

class UserCreate(UserBase):
    password : str = Field(ge=8)

class UserOut(UserBase):
    id : int 
    is_active : bool
 
    model_config= ConfigDict(from_attributes = True)  