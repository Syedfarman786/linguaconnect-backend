from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
import uuid

class LanguageRoomModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: Optional[str] = Field(None, max_length=100)
    description: str = Field(..., min_length=10, max_length=500)
    host_id: str = Field(...)
    languages: List[str] = Field(..., min_items=1, max_items=3)
    level: str = Field(..., pattern="^(Any Level|Beginner|Intermediate|Advanced|Upper Advanced)$")
    max_participants: int = Field(default=8, ge=2, le=20)
    current_participants: List[str] = Field(default_factory=list)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity: datetime = Field(default_factory=datetime.utcnow)
    settings: Dict = Field(default_factory=lambda: {
        "allow_mic": True,
        "allow_video": False,
        "is_private": False
    })

class RoomCreate(BaseModel):
    title: Optional[str] = Field(None, max_length=100)
    description: str = Field(..., min_length=10, max_length=500)
    languages: List[str] = Field(..., min_items=1, max_items=3)
    level: str = Field(..., pattern="^(Any Level|Beginner|Intermediate|Advanced|Upper Advanced)$")
    max_participants: int = Field(default=8, ge=2, le=20)
    settings: Optional[Dict] = None

class RoomUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, min_length=10, max_length=500)
    level: Optional[str] = Field(None, pattern="^(Any Level|Beginner|Intermediate|Advanced|Upper Advanced)$")
    max_participants: Optional[int] = Field(None, ge=2, le=20)
    settings: Optional[Dict] = None

class RoomResponse(BaseModel):
    id: str
    title: Optional[str]
    description: str
    host_id: str
    host_username: Optional[str] = None
    host_avatar: Optional[str] = None
    host_is_online: Optional[bool] = None
    languages: List[str]
    level: str
    max_participants: int
    current_participants: List[str]
    participant_count: int
    is_full: bool
    is_active: bool
    created_at: datetime
    last_activity: datetime
    settings: Dict
    participants_info: Optional[List[Dict]] = None

class RoomListResponse(BaseModel):
    rooms: List[RoomResponse]
    total: int
    limit: int
    offset: int