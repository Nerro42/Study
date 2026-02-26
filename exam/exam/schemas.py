from pydantic import BaseModel, Field


class User(BaseModel):
    username: str = Field(..., min_length=3)
    age: int = Field(..., ge=0, le=130)

class GrantRoleSchema(BaseModel):
    username: str = Field(..., min_length=3)
    role: str

class UpdateAgeSchema(BaseModel):
    username: str = Field(..., min_length=3)
    age: int = Field(..., ge=0, le=130)