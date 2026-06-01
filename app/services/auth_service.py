from datetime import UTC, datetime, timedelta
from secrets import randbelow

from sqlalchemy.orm import Session

try:
    # Package import path used by: uvicorn app.main:app --reload
    from ..models import User, UserOTP
except ImportError:
    # Direct import path used by: cd app && uvicorn main:app --reload
    from models import User, UserOTP

OTP_EXPIRY_MINUTES = 5


def utc_now() -> datetime:
    """Return one consistent UTC timestamp for OTP expiry calculations."""
    return datetime.now(UTC)


def generate_otp() -> str:
    """Create a secure random 6 digit OTP as text so leading zeroes are kept."""
    return f"{randbelow(1_000_000):06d}"


def get_user_by_mobile_number(db: Session, mobile_number: str) -> type[User] | None:
    """Read one user by mobile number from the database."""
    return db.query(User).filter(User.mobile_number == mobile_number).first()


def get_user_by_email(db: Session, email: str) -> type[User] | None:
    """Read one user by email from the database."""
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, mobile_number: str) -> User:
    """Create a user during registration."""
    user = User(mobile_number=mobile_number)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_user_with_email(db: Session, email: str) -> User:
    """Create a user during email registration."""
    user = User(email=email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_or_replace_otp(db: Session, user: User, purpose: str) -> tuple[UserOTP, str]:
    """Store a fresh OTP and mark older OTPs for the same user/purpose as used."""
    db.query(UserOTP).filter(
        UserOTP.user_id == user.id,
        UserOTP.purpose == purpose,
        UserOTP.is_used.is_(False),
    ).update({"is_used": True}, synchronize_session=False)

    otp_code = generate_otp()
    otp = UserOTP(
        user_id=user.id,
        otp_code=otp_code,
        purpose=purpose,
        expires_at=utc_now() + timedelta(minutes=OTP_EXPIRY_MINUTES),
    )
    db.add(otp)
    db.commit()
    db.refresh(otp)
    return otp, otp_code


def verify_latest_otp(db: Session, user: User, otp_code: str, allowed_purposes: tuple[str, ...]) -> bool:
    """Verify the newest unused OTP for this user and auth method."""
    otp = (
        db.query(UserOTP)
        .filter(
            UserOTP.user_id == user.id,
            UserOTP.otp_code == otp_code,
            UserOTP.purpose.in_(allowed_purposes),
            UserOTP.is_used.is_(False),
        )
        .order_by(UserOTP.created_at.desc())
        .first()
    )

    if otp is None:
        return False

    expires_at = otp.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)

    if expires_at < utc_now():
        return False

    # Marking the OTP as used prevents the same OTP from being submitted again.
    otp.is_used = True
    db.commit()
    return True
