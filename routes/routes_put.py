from auth import create_access_token, hash_password, verify_password, get_current_user
from database import get_db
from fastapi import FastAPI, HTTPException, Depends, APIRouter
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from models import User
from schemas import ChangeEmail
from sqlalchemy.orm import Session
from helper import generate_otp, send_otp_email
from smtplib import SMTP

router = APIRouter()

@router.put("/change-email")
def change_email(
    pass_user: ChangeEmail,
    db_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if not db_user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    current_user = db.query(User).filter(User.email == db_user.email).first()

    existing = db.query(User).filter(User.email == pass_user.new_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="New Selected Email Already Exists")

    if not pass_user.otp == current_user.otp:
        raise HTTPException(status_code=400, detail="INcorrect OTP")
    
    current_user.email = pass_user.new_email
    db.commit()
    db.refresh(current_user)
    return {"message": "Email Changed Successfully. Please Log-in Again"}
