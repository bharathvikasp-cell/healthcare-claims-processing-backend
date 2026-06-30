from enum import Enum

class UserRole(str, Enum):
    admin = "admin"
    claims_processor = "claims_processor"
    auditor = "auditor"
    viewer = "viewer"

class ClaimStatus(str, Enum):
    received = "received"
    validating = "validating"
    pending_prior_auth = "pending_prior_auth"
    in_adjudication = "in_adjudication"
    approved = "approved"
    denied = "denied"
    paid = "paid"
    appealed = "appealed"
    reversed = "reversed"

class ExceptionStatus(str, Enum):
    open = "open"
    assigned = "assigned"
    resolved = "resolved"

class AppealStatus(str, Enum):
    submitted = "submitted"
    under_review = "under_review"
    upheld = "upheld"
    overturned = "overturned"
