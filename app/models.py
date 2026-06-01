from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

try:
    # Package import path used by: uvicorn app.main:app --reload
    from .database import Base
except ImportError:
    # Direct import path used by: cd app && uvicorn main:app --reload
    from database import Base


class User(Base):
    """Database table for registered users."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    # Mobile number is optional because users can register with email instead.
    # It remains unique so one mobile number identifies only one user.
    mobile_number = Column(String(15), unique=True, index=True, nullable=True)

    # Email is optional for mobile users, but unique when present so one email
    # address identifies only one user account.
    email = Column(String(255), unique=True, index=True, nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    otps = relationship("UserOTP", back_populates="user", cascade="all, delete-orphan")


class UserOTP(Base):
    """Database table for mobile OTP login and registration codes."""

    __tablename__ = "user_otps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Plain OTP storage is simple for learning and debugging. In production,
    # store a hash instead of the real OTP and send the real OTP only by SMS.
    otp_code = Column(String(6), nullable=False)

    purpose = Column(String(20), nullable=False)
    is_used = Column(Boolean, nullable=False, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="otps")
