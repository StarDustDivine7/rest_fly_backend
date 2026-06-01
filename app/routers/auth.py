from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

try:
    # Package import path used by: uvicorn app.main:app --reload
    from ..database import get_db
    from ..schemas.auth import (
        AuthSuccessResponse,
        EmailRequest,
        MobileNumberRequest,
        OTPResponse,
        VerifyEmailOTPRequest,
        VerifyOTPRequest,
    )
    from ..services.auth_service import (
        OTP_EXPIRY_MINUTES,
        create_or_replace_otp,
        create_user,
        create_user_with_email,
        get_user_by_email,
        get_user_by_mobile_number,
        verify_latest_otp,
    )
except ImportError:
    # Direct import path used by: cd app && uvicorn main:app --reload
    from database import get_db
    from schemas.auth import (
        AuthSuccessResponse,
        EmailRequest,
        MobileNumberRequest,
        OTPResponse,
        VerifyEmailOTPRequest,
        VerifyOTPRequest,
    )
    from services.auth_service import (
        OTP_EXPIRY_MINUTES,
        create_or_replace_otp,
        create_user,
        create_user_with_email,
        get_user_by_email,
        get_user_by_mobile_number,
        verify_latest_otp,
    )

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=OTPResponse, status_code=status.HTTP_201_CREATED)
def register_user(data: MobileNumberRequest, db: Session = Depends(get_db)):
    """Register a new mobile number and create its first OTP."""
    existing_user = get_user_by_mobile_number(db, data.mobile_number)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Mobile number is already registered. Please login.",
        )

    user = create_user(db, data.mobile_number)
    _, otp_code = create_or_replace_otp(db, user, purpose="register")

    return {
        "status": "success",
        "message": "User registered and OTP generated.",
        "user": user,
        "otp_code": otp_code,
        "expires_in_minutes": OTP_EXPIRY_MINUTES,
    }


@router.post("/register-email", response_model=OTPResponse, status_code=status.HTTP_201_CREATED)
def register_user_with_email(data: EmailRequest, db: Session = Depends(get_db)):
    """Register a new email address and create its first OTP."""
    existing_user = get_user_by_email(db, data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered. Please login.",
        )

    user = create_user_with_email(db, data.email)
    _, otp_code = create_or_replace_otp(db, user, purpose="email_register")

    return {
        "status": "success",
        "message": "User registered with email and OTP generated.",
        "user": user,
        "otp_code": otp_code,
        "expires_in_minutes": OTP_EXPIRY_MINUTES,
    }


@router.post("/login", response_model=OTPResponse)
def login_user(data: MobileNumberRequest, db: Session = Depends(get_db)):
    """Generate an OTP for an already registered mobile number."""
    user = get_user_by_mobile_number(db, data.mobile_number)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please register first.",
        )

    _, otp_code = create_or_replace_otp(db, user, purpose="login")

    return {
        "status": "success",
        "message": "Login OTP generated.",
        "user": user,
        "otp_code": otp_code,
        "expires_in_minutes": OTP_EXPIRY_MINUTES,
    }


@router.post("/login-email", response_model=OTPResponse)
def login_user_with_email(data: EmailRequest, db: Session = Depends(get_db)):
    """Generate an OTP for an already registered email address."""
    user = get_user_by_email(db, data.email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please register first.",
        )

    _, otp_code = create_or_replace_otp(db, user, purpose="email_login")

    return {
        "status": "success",
        "message": "Email login OTP generated.",
        "user": user,
        "otp_code": otp_code,
        "expires_in_minutes": OTP_EXPIRY_MINUTES,
    }


@router.post("/verify-otp", response_model=AuthSuccessResponse)
def verify_otp(data: VerifyOTPRequest, db: Session = Depends(get_db)):
    """Check the OTP submitted by the user for registration or login."""
    user = get_user_by_mobile_number(db, data.mobile_number)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    if not verify_latest_otp(db, user, data.otp_code, allowed_purposes=("register", "login")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP is invalid or expired.",
        )

    return {
        "status": "success",
        "message": "OTP verified successfully.",
        "user": user,
    }


@router.post("/verify-email-otp", response_model=AuthSuccessResponse)
def verify_email_otp(data: VerifyEmailOTPRequest, db: Session = Depends(get_db)):
    """Check the OTP submitted by the user for email registration or login."""
    user = get_user_by_email(db, data.email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    if not verify_latest_otp(
        db,
        user,
        data.otp_code,
        allowed_purposes=("email_register", "email_login"),
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP is invalid or expired.",
        )

    return {
        "status": "success",
        "message": "Email OTP verified successfully.",
        "user": user,
    }
