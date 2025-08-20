from motor.motor_asyncio import AsyncIOMotorClient
import os
from typing import List
from datetime import datetime

# Sample data for initial database seeding
SAMPLE_LANGUAGES = [
    {"code": "en", "name": "English", "native_name": "English", "active_rooms": 394, "total_learners": 2500},
    {"code": "es", "name": "Spanish", "native_name": "Español", "active_rooms": 156, "total_learners": 1800},
    {"code": "fr", "name": "French", "native_name": "Français", "active_rooms": 128, "total_learners": 1200},
    {"code": "de", "name": "German", "native_name": "Deutsch", "active_rooms": 95, "total_learners": 800},
    {"code": "ja", "name": "Japanese", "native_name": "日本語", "active_rooms": 87, "total_learners": 950},
    {"code": "ko", "name": "Korean", "native_name": "한국어", "active_rooms": 76, "total_learners": 600},
    {"code": "it", "name": "Italian", "native_name": "Italiano", "active_rooms": 65, "total_learners": 450},
    {"code": "pt", "name": "Portuguese", "native_name": "Português", "active_rooms": 58, "total_learners": 400},
    {"code": "zh", "name": "Chinese", "native_name": "中文", "active_rooms": 54, "total_learners": 700},
    {"code": "ar", "name": "Arabic", "native_name": "العربية", "active_rooms": 47, "total_learners": 380},
    {"code": "ru", "name": "Russian", "native_name": "Русский", "active_rooms": 43, "total_learners": 320},
    {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "active_rooms": 41, "total_learners": 280},
    {"code": "nl", "name": "Dutch", "native_name": "Nederlands", "active_rooms": 32, "total_learners": 200},
    {"code": "sv", "name": "Swedish", "native_name": "Svenska", "active_rooms": 28, "total_learners": 150}
]

SAMPLE_USERS = [
    {
        "username": "Maria",
        "email": "maria@example.com",
        "bio": "Native Spanish speaker looking to practice English conversation. Love discussing travel, culture, and food!",
        "avatar": "https://i.pravatar.cc/150?img=44",
        "native_languages": ["Spanish"],
        "learning_languages": ["English"],
        "is_online": True,
        "proficiency_levels": {"English": "Intermediate"},
        "preferences": {"conversation_speed": "Normal", "topics": ["travel", "food", "culture"]}
    },
    {
        "username": "Pierre",
        "email": "pierre@example.com",
        "bio": "Bonjour! French teacher from Paris. Happy to help with pronunciation and grammar while improving my English.",
        "avatar": "https://i.pravatar.cc/150?img=12",
        "native_languages": ["French"],
        "learning_languages": ["English"],
        "is_online": True,
        "proficiency_levels": {"English": "Advanced"},
        "preferences": {"conversation_speed": "Normal", "topics": ["teaching", "grammar", "culture"]}
    },
    {
        "username": "Akiko",
        "email": "akiko@example.com",
        "bio": "こんにちは！Japanese student interested in anime, technology, and cultural exchange.",
        "avatar": "https://i.pravatar.cc/150?img=47",
        "native_languages": ["Japanese"],
        "learning_languages": ["English"],
        "is_online": False,
        "proficiency_levels": {"English": "Intermediate"},
        "preferences": {"conversation_speed": "Slow", "topics": ["anime", "technology", "culture"]}
    },
    {
        "username": "Hans",
        "email": "hans@example.com",
        "bio": "Guten Tag! Engineering student from Munich. Let's discuss technology, philosophy, and German culture.",
        "avatar": "https://i.pravatar.cc/150?img=15",
        "native_languages": ["German"],
        "learning_languages": ["English"],
        "is_online": True,
        "proficiency_levels": {"English": "Upper Advanced"},
        "preferences": {"conversation_speed": "Fast", "topics": ["technology", "philosophy", "engineering"]}
    },
    {
        "username": "Jisoo",
        "email": "jisoo@example.com",
        "bio": "안녕하세요! K-pop fan and Korean language enthusiast. Let's practice together!",
        "avatar": "https://i.pravatar.cc/150?img=41",
        "native_languages": ["Korean"],
        "learning_languages": ["English"],
        "is_online": True,
        "proficiency_levels": {"English": "Intermediate"},
        "preferences": {"conversation_speed": "Normal", "topics": ["kpop", "culture", "music"]}
    }
]

async def init_database(db):
    """Initialize database with sample data if collections are empty"""
    
    # Initialize languages collection
    languages_count = await db.languages.count_documents({})
    if languages_count == 0:
        await db.languages.insert_many(SAMPLE_LANGUAGES)
        print(f"✅ Initialized {len(SAMPLE_LANGUAGES)} languages")
    
    # Initialize users collection
    users_count = await db.users.count_documents({})
    if users_count == 0:
        # Add timestamps to users
        for user in SAMPLE_USERS:
            user["joined_at"] = datetime.utcnow()
            user["last_seen"] = datetime.utcnow()
        
        await db.users.insert_many(SAMPLE_USERS)
        print(f"✅ Initialized {len(SAMPLE_USERS)} users")
    
    # Create indexes for better performance
    await db.users.create_index("username", unique=True)
    await db.users.create_index("email", unique=True)
    await db.languages.create_index("code", unique=True)
    await db.rooms.create_index("languages")
    await db.rooms.create_index("level")
    await db.rooms.create_index("is_active")
    
    print("✅ Database initialization completed")