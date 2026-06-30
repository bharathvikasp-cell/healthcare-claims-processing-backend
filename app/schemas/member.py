from datetime import date
from pydantic import BaseModel, Field

class MemberCreate(BaseModel):
    member_number: str = Field(examples=["MBR-10001"])
    first_name: str = Field(examples=["Ana"])
    last_name: str = Field(examples=["Rivera"])
    date_of_birth: date = Field(examples=["1987-04-12"])
    plan_code: str = Field(examples=["PPO-GOLD"])
    coverage_active: bool = True

class MemberRead(MemberCreate):
    id: str
    model_config = {"from_attributes": True}
