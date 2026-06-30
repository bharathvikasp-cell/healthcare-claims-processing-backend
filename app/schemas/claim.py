from __future__ import annotations
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field

class ClaimLineCreate(BaseModel):
    line_number: int = Field(ge=1, examples=[1])
    procedure_code: str = Field(examples=["97110"])
    units: int = Field(ge=1, examples=[2])
    charge_amount: Decimal = Field(gt=0, examples=[250.00])

class ClaimCreate(BaseModel):
    provider_id: str
    member_id: str
    service_date: date
    diagnosis_code: str = Field(examples=["M54.50"])
    procedure_code: str = Field(examples=["97110"])
    billed_amount: Decimal = Field(gt=0, examples=[500.00])
    prior_auth_number: str | None = Field(default=None, examples=["PA-2026-0001"])
    lines: list[ClaimLineCreate] = Field(default_factory=list)

class ClaimRead(BaseModel):
    id: str
    claim_number: str
    provider_id: str
    member_id: str
    service_date: date
    diagnosis_code: str
    procedure_code: str
    billed_amount: Decimal
    allowed_amount: Decimal
    paid_amount: Decimal
    status: str
    denial_code: str | None
    denial_reason: str | None
    prior_auth_required: bool
    prior_auth_number: str | None
    version: int
    model_config = {"from_attributes": True}

class ClaimStatusUpdate(BaseModel):
    status: str = Field(examples=["in_adjudication"])

class AppealCreate(BaseModel):
    submitted_by: str = Field(examples=["Provider office"])
    reason: str = Field(examples=["Clinical documentation attached for reconsideration."])

class AppealRead(BaseModel):
    id: str
    claim_id: str
    submitted_by: str
    reason: str
    status: str
    resolution_notes: str | None
    model_config = {"from_attributes": True}

class PaymentRead(BaseModel):
    id: str
    claim_id: str
    payment_reference: str
    amount: Decimal
    payment_status: str
    model_config = {"from_attributes": True}

class ExceptionRead(BaseModel):
    id: str
    claim_id: str
    reason_code: str
    description: str
    status: str
    assigned_to: str | None
    model_config = {"from_attributes": True}
