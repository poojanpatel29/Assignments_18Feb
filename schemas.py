from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr

class VerifyEmail(BaseModel):
    email: EmailStr
    otp: int

class ChangePassword(BaseModel):
    email: EmailStr
    old_password: str
    new_password: str

class ChangeEmail(BaseModel):
    old_email: EmailStr
    new_email: EmailStr
    otp: int

class ChangeEmailOTP(BaseModel):
    email: EmailStr

class ForgotEmail(BaseModel):
    email: EmailStr

class ReSetPass(BaseModel):
    password: str