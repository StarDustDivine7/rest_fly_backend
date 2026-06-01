import re

from pydantic import BaseModel, Field, field_validator


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class MobileNumberRequest(BaseModel):
    """Request body used when a user starts registration or login."""

    mobile_number: str = Field(..., min_length=10, max_length=15)

    @field_validator("mobile_number")
    @classmethod
    def validate_mobile_number(cls, value: str) -> str:
        cleaned = value.strip()

        # Accept digits only so database uniqueness stays predictable. If your
        # frontend sends country codes, send them as digits too, for example
        # 919876543210.
        if not cleaned.isdigit():
            raise ValueError("mobile_number must contain digits only")

        return cleaned


class EmailRequest(BaseModel):
    """Request body used when a user starts email registration or login."""

    email: str = Field(..., min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()

        # Regex is used here because you asked to check email format manually.
        # It catches common invalid values before saving anything to database.
        if EMAIL_REGEX.fullmatch(cleaned) is None:
            raise ValueError("email must be a valid email address")

        return cleaned


class VerifyOTPRequest(MobileNumberRequest):
    """Request body used when the user submits the OTP."""

    otp_code: str = Field(..., min_length=6, max_length=6)

    @field_validator("otp_code")
    @classmethod
    def validate_otp_code(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit():
            raise ValueError("otp_code must contain digits only")
        return cleaned


class VerifyEmailOTPRequest(EmailRequest):
    """Request body used when the user submits an email OTP."""

    otp_code: str = Field(..., min_length=6, max_length=6)

    @field_validator("otp_code")
    @classmethod
    def validate_otp_code(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit():
            raise ValueError("otp_code must contain digits only")
        return cleaned


class UserResponse(BaseModel):
    id: int
    mobile_number: str | None
    email: str | None

    model_config = {"from_attributes": True}


class OTPResponse(BaseModel):
    status: str
    message: str
    user: UserResponse

    # The OTP is returned only because this project has no SMS provider yet.
    # Remove this field after connecting Twilio, MSG91, Firebase, etc.
    otp_code: str
    expires_in_minutes: int


class AuthSuccessResponse(BaseModel):
    status: str
    message: str
    user: UserResponse
