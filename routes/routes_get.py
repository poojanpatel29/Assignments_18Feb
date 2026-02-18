from auth import create_access_token, get_current_user, hash_password, verify_password
from database import get_db
from fastapi import FastAPI, HTTPException, Depends, APIRouter
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from models import User
from schemas import UserCreate, UserLogin, Token, UserResponse
from sqlalchemy.orm import Session

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user