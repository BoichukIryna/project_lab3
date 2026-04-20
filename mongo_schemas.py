from pydantic import BaseModel
from typing import Optional

class ClientBase(BaseModel):
    name: str
    email: str
    age: int

class ClientCreate(ClientBase):
    pass

class ClientOut(ClientBase):
    id: str
    role: Optional[str] = "user"

class PolicyBase(BaseModel):
    policy_number: str
    sum_insured: float
    client_id: str

class PolicyCreate(PolicyBase):
    pass

class PolicyOut(PolicyBase):
    id: str
    status: str

class RiskBase(BaseModel):
    name: str
    severity: str

class RiskCreate(RiskBase):
    pass

class RiskOut(RiskBase):
    id: str