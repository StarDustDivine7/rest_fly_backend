"""Compatibility imports for older code that imports schemas_postgreSQL.py.

New code should import from app.schemas.auth because schemas are grouped by
feature in the folder structure.
"""

try:
    from .schemas.auth import (
        AuthSuccessResponse,
        EmailRequest,
        MobileNumberRequest,
        OTPResponse,
        VerifyEmailOTPRequest,
        VerifyOTPRequest,
    )
except ImportError:
    from schemas.auth import (
        AuthSuccessResponse,
        EmailRequest,
        MobileNumberRequest,
        OTPResponse,
        VerifyEmailOTPRequest,
        VerifyOTPRequest,
    )
