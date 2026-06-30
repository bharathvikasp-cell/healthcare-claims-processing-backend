from pydantic import BaseModel, Field

class ProviderCreate(BaseModel):
    npi: str = Field(min_length=10, max_length=10, examples=["1234567890"])
    name: str = Field(examples=["North Texas Orthopedic Group"])
    specialty: str = Field(examples=["Orthopedics"])
    network_status: str = Field(default="in_network", examples=["in_network"])
    tax_id: str = Field(examples=["75-1234567"])

class ProviderRead(ProviderCreate):
    id: str
    is_active: bool
    model_config = {"from_attributes": True}
