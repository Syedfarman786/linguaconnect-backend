from fastapi import FastAPI, APIRouter, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from typing import List, Optional
from datetime import datetime
import uuid
from bson import ObjectId

# Import models
from models.user import UserModel, UserCreate, UserUpdate, UserResponse
from models.room import LanguageRoomModel, RoomCreate, RoomUpdate, RoomResponse, RoomListResponse
from models.language import LanguageModel, LanguageResponse, LanguageCreate

# Import database initialization
from database.db_init import init_database

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="LinguaConnect API", version="1.0.0")

# Create API router
api_router = APIRouter(prefix="/api")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize database on startup
@app.on_event("startup")
async def startup_db_client():
    await init_database(db)
    logger.info("✅ LinguaConnect API started successfully")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

# Health check endpoint
@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# Language endpoints
@api_router.get("/languages", response_model=List[LanguageResponse])
async def get_languages():
    """Get all supported languages with statistics"""
    languages_cursor = db.languages.find({})
    languages = await languages_cursor.to_list(1000)
    
    # Update room counts in real-time
    for language in languages:
        room_count = await db.rooms.count_documents({
            "languages": language["name"],
            "is_active": True
        })
        language["active_rooms"] = room_count
        language["id"] = str(language.get("_id", language.get("id", "")))
    
    return languages

@api_router.get("/languages/popular", response_model=List[LanguageResponse])
async def get_popular_languages():
    """Get popular languages sorted by active rooms"""
    languages_cursor = db.languages.find({}).sort("active_rooms", -1).limit(10)
    languages = await languages_cursor.to_list(10)
    
    for language in languages:
        language["id"] = str(language.get("_id", language.get("id", "")))
    
    return languages

# Room endpoints
@api_router.get("/rooms", response_model=RoomListResponse)
async def get_rooms(
    language: Optional[str] = Query(None, description="Filter by language"),
    level: Optional[str] = Query(None, description="Filter by proficiency level"),
    search: Optional[str] = Query(None, description="Search in titles and descriptions"),
    is_online: Optional[bool] = Query(None, description="Filter by online hosts only"),
    availability: Optional[str] = Query("all", pattern="^(available|full|all)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Get language rooms with filtering and pagination"""
    
    # Build query filter
    query_filter = {"is_active": True}
    
    if language and language.lower() != "all":
        # Find language by code or name
        lang_doc = await db.languages.find_one({
            "$or": [
                {"code": language.lower()},
                {"name": {"$regex": language, "$options": "i"}}
            ]
        })
        if lang_doc:
            query_filter["languages"] = {"$regex": lang_doc["name"], "$options": "i"}
    
    if level:
        query_filter["level"] = level
    
    if search:
        query_filter["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"host_id": {"$regex": search, "$options": "i"}}
        ]
    
    # Handle availability filter
    if availability == "available":
        query_filter["$expr"] = {"$lt": [{"$size": "$current_participants"}, "$max_participants"]}
    elif availability == "full":
        query_filter["$expr"] = {"$gte": [{"$size": "$current_participants"}, "$max_participants"]}
    
    # Get total count
    total = await db.rooms.count_documents(query_filter)
    
    # Get rooms with pagination
    rooms_cursor = db.rooms.find(query_filter).sort("last_activity", -1).skip(offset).limit(limit)
    rooms = await rooms_cursor.to_list(limit)
    
    # Enhance rooms with host information
    enhanced_rooms = []
    for room in rooms:
        # Get host information
        host = await db.users.find_one({"username": room["host_id"]})
        
        room_response = {
            "id": str(room.get("_id", room.get("id", ""))),
            "title": room.get("title"),
            "description": room["description"],
            "host_id": room["host_id"],
            "host_username": host["username"] if host else room["host_id"],
            "host_avatar": host.get("avatar") if host else None,
            "host_is_online": host.get("is_online", False) if host else False,
            "languages": room["languages"],
            "level": room["level"],
            "max_participants": room["max_participants"],
            "current_participants": room.get("current_participants", []),
            "participant_count": len(room.get("current_participants", [])),
            "is_full": len(room.get("current_participants", [])) >= room["max_participants"],
            "is_active": room["is_active"],
            "created_at": room["created_at"],
            "last_activity": room["last_activity"],
            "settings": room.get("settings", {})
        }
        enhanced_rooms.append(room_response)
    
    return {
        "rooms": enhanced_rooms,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@api_router.post("/rooms", response_model=RoomResponse)
async def create_room(room_data: RoomCreate, host_username: str = Query(..., description="Host username")):
    """Create a new language room"""
    
    # Verify host exists
    host = await db.users.find_one({"username": host_username})
    if not host:
        raise HTTPException(status_code=404, detail="Host user not found")
    
    # Create room
    room = LanguageRoomModel(
        title=room_data.title,
        description=room_data.description,
        host_id=host_username,
        languages=room_data.languages,
        level=room_data.level,
        max_participants=room_data.max_participants,
        settings=room_data.settings or {}
    )
    
    # Insert into database
    result = await db.rooms.insert_one(room.dict())
    room_id = str(result.inserted_id)
    
    # Return created room
    created_room = await db.rooms.find_one({"_id": result.inserted_id})
    created_room["id"] = room_id
    
    return {
        "id": room_id,
        "title": created_room.get("title"),
        "description": created_room["description"],
        "host_id": created_room["host_id"],
        "host_username": host["username"],
        "host_avatar": host.get("avatar"),
        "host_is_online": host.get("is_online", False),
        "languages": created_room["languages"],
        "level": created_room["level"],
        "max_participants": created_room["max_participants"],
        "current_participants": created_room.get("current_participants", []),
        "participant_count": 0,
        "is_full": False,
        "is_active": created_room["is_active"],
        "created_at": created_room["created_at"],
        "last_activity": created_room["last_activity"],
        "settings": created_room.get("settings", {})
    }

@api_router.post("/rooms/{room_id}/join")
async def join_room(room_id: str, username: str = Query(..., description="Username to join")):
    """Join a language room"""
    
    # Find room - try ObjectId first, then string id
    room = None
    try:
        # Try as MongoDB ObjectId
        room = await db.rooms.find_one({"_id": ObjectId(room_id)})
    except:
        pass
    
    if not room:
        # Try as string id field
        room = await db.rooms.find_one({"id": room_id})
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Check if room is full
    current_participants = room.get("current_participants", [])
    if len(current_participants) >= room["max_participants"]:
        raise HTTPException(status_code=400, detail="Room is full")
    
    # Check if user already in room
    if username in current_participants:
        raise HTTPException(status_code=400, detail="User already in room")
    
    # Add user to room
    updated_participants = current_participants + [username]
    
    # Update using the correct identifier
    update_filter = {"_id": room["_id"]} if "_id" in room else {"id": room_id}
    await db.rooms.update_one(
        update_filter,
        {
            "$set": {
                "current_participants": updated_participants,
                "last_activity": datetime.utcnow()
            }
        }
    )
    
    return {"message": "Successfully joined room", "participant_count": len(updated_participants)}

@api_router.post("/rooms/{room_id}/leave")
async def leave_room(room_id: str, username: str = Query(..., description="Username to leave")):
    """Leave a language room"""
    
    # Find room - try ObjectId first, then string id
    room = None
    try:
        # Try as MongoDB ObjectId
        room = await db.rooms.find_one({"_id": ObjectId(room_id)})
    except:
        pass
    
    if not room:
        # Try as string id field
        room = await db.rooms.find_one({"id": room_id})
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Remove user from room
    current_participants = room.get("current_participants", [])
    if username not in current_participants:
        raise HTTPException(status_code=400, detail="User not in room")
    
    updated_participants = [p for p in current_participants if p != username]
    
    # Update using the correct identifier
    update_filter = {"_id": room["_id"]} if "_id" in room else {"id": room_id}
    await db.rooms.update_one(
        update_filter,
        {
            "$set": {
                "current_participants": updated_participants,
                "last_activity": datetime.utcnow()
            }
        }
    )
    
    return {"message": "Successfully left room", "participant_count": len(updated_participants)}

# User endpoints
@api_router.get("/users", response_model=List[UserResponse])
async def get_users(limit: int = Query(50, ge=1, le=100)):
    """Get all users"""
    users_cursor = db.users.find({}).limit(limit)
    users = await users_cursor.to_list(limit)
    
    for user in users:
        user["id"] = str(user.get("_id", user.get("id", "")))
    
    return users

@api_router.post("/users", response_model=UserResponse)
async def create_user(user_data: UserCreate):
    """Create a new user"""
    
    # Check if username or email already exists
    existing_user = await db.users.find_one({
        "$or": [
            {"username": user_data.username},
            {"email": user_data.email}
        ]
    })
    
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    # Create user
    user = UserModel(**user_data.dict())
    result = await db.users.insert_one(user.dict())
    
    # Return created user
    created_user = await db.users.find_one({"_id": result.inserted_id})
    created_user["id"] = str(result.inserted_id)
    
    return created_user

# Include the router in the main app
app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)