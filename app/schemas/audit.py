from __future__ import annotations
from pydantic import BaseModel

class AuditLogRead(BaseModel):
    id: str
    actor_user_id: str | None
    action: str
    entity_type: str
    entity_id: str
    detail: str
    model_config = {"from_attributes": True}
