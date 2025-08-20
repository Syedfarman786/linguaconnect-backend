import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Sample rooms data
SAMPLE_ROOMS = [
    {
        "title": "Spanish-English Exchange",
        "description": "Native Spanish speaker looking to practice English conversation. Love discussing travel, culture, and food!",
        "host_id": "Maria",
        "languages": ["Spanish", "English"],
        "level": "Intermediate",
        "max_participants": 6,
        "current_participants": ["Juan", "Alice"],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": False, "is_private": False}
    },
    {
        "title": "French Language Café",
        "description": "Bonjour! French teacher from Paris. Happy to help with pronunciation and grammar while improving my English.",
        "host_id": "Pierre",
        "languages": ["French", "English"],
        "level": "Advanced",
        "max_participants": 8,
        "current_participants": [],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": False, "is_private": False}
    },
    {
        "title": "Japanese Culture & Language",
        "description": "こんにちは！Japanese student interested in anime, technology, and cultural exchange.",
        "host_id": "Akiko",
        "languages": ["Japanese", "English"],
        "level": "Any Level",
        "max_participants": 5,
        "current_participants": ["Mike"],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": True, "is_private": False}
    },
    {
        "title": "German Engineering Talk",
        "description": "Guten Tag! Engineering student from Munich. Let's discuss technology, philosophy, and German culture.",
        "host_id": "Hans",
        "languages": ["German"],
        "level": "Upper Advanced",
        "max_participants": 4,
        "current_participants": ["Sarah", "Tom", "Lisa"],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": False, "is_private": False}
    },
    {
        "title": "K-pop & Korean Language",
        "description": "안녕하세요! K-pop fan and Korean language enthusiast. Let's practice together!",
        "host_id": "Jisoo",
        "languages": ["Korean", "English"],
        "level": "Intermediate",
        "max_participants": 8,
        "current_participants": ["Emma", "David", "Sophie"],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": False, "is_private": False}
    },
    {
        "title": "Italian Cooking & Language",
        "description": "Ciao! Chef from Rome. Love talking about Italian cuisine, travel, and Mediterranean culture.",
        "host_id": "Luca",
        "languages": ["Italian", "English"],
        "level": "Any Level",
        "max_participants": 6,
        "current_participants": [],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": False, "is_private": False}
    },
    {
        "title": "Portuguese & Spanish Exchange",
        "description": "Olá! Brazilian Portuguese teacher. Fluent in Spanish too. Let's practice together!",
        "host_id": "Isabella",
        "languages": ["Portuguese", "Spanish"],
        "level": "Advanced",
        "max_participants": 5,
        "current_participants": ["Carlos"],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": True, "is_private": False}
    },
    {
        "title": "Chinese Business Language",
        "description": "你好！Software developer from Shanghai. Interested in technology, business, and cultural exchange.",
        "host_id": "Wei",
        "languages": ["Chinese", "English"],
        "level": "Intermediate",
        "max_participants": 4,
        "current_participants": ["Anna", "Robert", "Jenny", "Mark"],
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_activity": datetime.utcnow(),
        "settings": {"allow_mic": True, "allow_video": False, "is_private": False}
    }
]

async def seed_rooms():
    # MongoDB connection
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    try:
        # Check if rooms already exist
        rooms_count = await db.rooms.count_documents({})
        if rooms_count > 0:
            print(f"✅ Database already has {rooms_count} rooms")
            return
        
        # Insert sample rooms
        result = await db.rooms.insert_many(SAMPLE_ROOMS)
        print(f"✅ Successfully seeded {len(result.inserted_ids)} rooms")
        
        # Print the inserted room IDs
        for i, room_id in enumerate(result.inserted_ids):
            print(f"   - {SAMPLE_ROOMS[i]['title']}: {room_id}")
            
    except Exception as e:
        print(f"❌ Error seeding rooms: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(seed_rooms())