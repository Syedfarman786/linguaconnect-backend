from pydantic import BaseModel, Field
from typing import Optional
import uuid

class LanguageModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str = Field(..., min_length=2, max_length=5)
    name: str = Field(..., min_length=1, max_length=50)
    native_name: Optional[str] = Field(None, max_length=50)
    active_rooms: int = Field(default=0, ge=0)
    total_learners: int = Field(default=0, ge=0)

class LanguageResponse(BaseModel):
    id: str
    code: str
    name: str
    native_name: Optional[str]
    active_rooms: int
    total_learners: int

class LanguageCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=5)
    name: str = Field(..., min_length=1, max_length=50)
    native_name: Optional[str] = Field(None, max_length=50)