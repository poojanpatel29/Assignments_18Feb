from auth import create_access_token, hash_password, verify_password, get_current_user
from database import get_db
from fastapi import FastAPI, HTTPException, Depends, APIRouter
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from models import User
from schemas import UserCreate, UserLogin, Token, VerifyEmail
from sqlalchemy.orm import Session
from helper import generate_otp, send_otp_email
from smtplib import SMTP

router = APIRouter()


@router.patch("/deactivate")
def deactivate_user(
    db_user: User = Depends(get_current_user), db: Session = Depends(get_db)):

    if not db_user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    active_user = db.query(User).filter(User.email == db_user.email).first()

    if not verify_password(db_user.password, active_user.password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    active_user.is_active = False
    db.commit()
    db.refresh(active_user)
    return {"message": "Account deactivated"}
