from datetime import date
from decimal import Decimal
from app.models.member import Member
from app.models.provider import Provider
from app.schemas.claim import ClaimCreate

PRIOR_AUTH_PROCEDURES = {"70553", "27447", "29881"}
DENIAL_CODES = {
    "MEMBER_INACTIVE": "Member coverage is inactive for the service date.",
    "PROVIDER_INACTIVE": "Provider is inactive or not eligible for payment.",
    "PRIOR_AUTH_REQUIRED": "Procedure requires prior authorization.",
    "INVALID_AMOUNT": "Billed amount must be greater than zero.",
    "FUTURE_SERVICE_DATE": "Service date cannot be in the future.",
}

def validate_claim(payload: ClaimCreate, member: Member, provider: Provider) -> list[tuple[str, str]]:
    errors: list[tuple[str, str]] = []
    if not member.coverage_active:
        errors.append(("MEMBER_INACTIVE", DENIAL_CODES["MEMBER_INACTIVE"]))
    if not provider.is_active:
        errors.append(("PROVIDER_INACTIVE", DENIAL_CODES["PROVIDER_INACTIVE"]))
    if payload.billed_amount <= Decimal("0"):
        errors.append(("INVALID_AMOUNT", DENIAL_CODES["INVALID_AMOUNT"]))
    if payload.service_date > date.today():
        errors.append(("FUTURE_SERVICE_DATE", DENIAL_CODES["FUTURE_SERVICE_DATE"]))
    if payload.procedure_code in PRIOR_AUTH_PROCEDURES and not payload.prior_auth_number:
        errors.append(("PRIOR_AUTH_REQUIRED", DENIAL_CODES["PRIOR_AUTH_REQUIRED"]))
    return errors

def requires_prior_auth(procedure_code: str) -> bool:
    return procedure_code in PRIOR_AUTH_PROCEDURES
