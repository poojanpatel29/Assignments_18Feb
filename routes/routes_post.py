from datetime import date, datetime, timedelta, timezone
from auth import create_access_token, hash_password, verify_password, get_current_user, create_reset_token
from config import settings
from database import get_db
from fastapi import FastAPI, HTTPException, Depends, APIRouter
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from models import User
from schemas import (
    UserCreate,
    UserLogin,
    Token,
    VerifyEmail,
    ChangePassword,
    ChangeEmailOTP,
    ForgotEmail,
    ReSetPass
)
from sqlalchemy.orm import Session
from helper import generate_otp, send_otp_email, send_otp_email_change, send_reset_token_email
from smtplib import SMTP
from jose import jwt,JWTError

router = APIRouter()


@router.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = hash_password(user.password)
    otp = generate_otp()
    is_verified = False
    is_active = False
    new_user = User(
        email=user.email,
        password=hashed_password,
        otp=otp,
        is_verified=is_verified,
        is_active=is_active,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    send_otp_email(user.email, otp)

    return {"message": "User created successfully"}


@router.post("/login")
def signup(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="User does not Exists")

    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    if not db_user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email not verified, please verify your email before logging in",
        )

    if not db_user.is_active:
        raise HTTPException(status_code=400, detail="Account is Deactivated")

    access_token = create_access_token(data={"email": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/verify")
def verify_email(user: VerifyEmail, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid email")

    if db_user.otp != user.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    db_user.is_verified = True
    db_user.is_active = True
    db.commit()
    db.refresh(db_user)
    return {"message": "Email verified successfully"}


@router.post("/change-password")
def change_password(
    pass_user: ChangePassword,
    db_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if not db_user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    current_user = db.query(User).filter(User.email == db_user.email).first()

    if not current_user.email == pass_user.email:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    old_password = pass_user.old_password
    new_password = pass_user.new_password

    if not verify_password(old_password, db_user.password):
        raise HTTPException(status_code=400, detail="Incorrect Password")

    hashed_password = hash_password(new_password)
    current_user.password = hashed_password
    db.commit()
    db.refresh(current_user)
    return {"message": "Password Changed Successfully"}


@router.post("/change_email_otp")
def email_change_otp(
    user: ChangeEmailOTP,
    db_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db_user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    current_user = db.query(User).filter(User.email == db_user.email).first()

    if not current_user.email == user.email:
        raise HTTPException(status_code=400, detail="Incorrect email")

    otp = generate_otp()
    current_user.otp = otp
    db.commit()
    db.refresh(current_user)
    send_otp_email_change(user.email, otp)
    return {"message": "OTP Sent"}


@router.post("/forget-password")
def forget_password(user: ForgotEmail, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="Reset Instructions Have been Sent")

    reset_token = create_reset_token(data={"email": user.email})
    db_user.reset_token=reset_token
    db_user.reset_token_expiry=datetime.now(timezone.utc) + timedelta(minutes=15)
    db.commit()
    send_reset_token_email(db_user.email,db_user.reset_token,db_user.reset_token_expiry)
    return {"message":"Reset Instructions Have been Sent"}

@router.post("/reset-password")
def reset(user: ReSetPass,dbuser: User = Depends(get_current_user),db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == dbuser.email).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")
    
    if dbuser.reset_token_expiry < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Token expired")
    
    db_user.password = hash_password(user.password)
    db_user.reset_token = None
    db_user.reset_token_expiry = None
    db.commit()
    db.refresh(db_user)
 
    return {"message": "Password reset successfully"}