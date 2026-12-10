from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

class PlayerCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=3, max_length=50)

class PlayerResponse(BaseModel):
    id: UUID
    username: str
    created_at: datetime
