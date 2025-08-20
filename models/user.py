from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict
from datetime import datetime
import uuid

class UserModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str = Field(..., min_length=3, max_length=30)
    email: EmailStr
    avatar: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
    native_languages: List[str] = Field(default_factory=list)
    learning_languages: List[str] = Field(default_factory=list)
    proficiency_levels: Dict[str, str] = Field(default_factory=dict)
    is_online: bool = Field(default=False)
    last_seen: datetime = Field(default_factory=datetime.utcnow)
    joined_at: datetime = Field(default_factory=datetime.utcnow)
    preferences: Dict = Field(default_factory=lambda: {
        "conversation_speed": "Normal",
        "topics": []
    })

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    email: EmailStr
    bio: Optional[str] = Field(None, max_length=500)
    native_languages: List[str] = Field(default_factory=list)
    learning_languages: List[str] = Field(default_factory=list)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=30)
    bio: Optional[str] = Field(None, max_length=500)
    avatar: Optional[str] = None
    native_languages: Optional[List[str]] = None
    learning_languages: Optional[List[str]] = None
    proficiency_levels: Optional[Dict[str, str]] = None
    preferences: Optional[Dict] = None

class UserResponse(BaseModel):
    id: str
    username: str
    avatar: Optional[str]
    bio: Optional[str]
    native_languages: List[str]
    learning_languages: List[str]
    is_online: bool
    last_seen: datetime
    joined_at: datetime