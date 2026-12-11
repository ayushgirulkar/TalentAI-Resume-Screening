
from pydantic import BaseModel, EmailStr, Field


class HRSignup(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class HRLogin(BaseModel):
    email: EmailStr
    password: str


class HRResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: HRResponse
