import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config.config import settings

async def clear_db():
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.DB_NAME]
    
    print("Clearing 'sessions' collection...")
    await db.sessions.delete_many({})
    
    print("Clearing 'qc_reports' collection...")
    await db.qc_reports.delete_many({})
    
    print("Database cleared.")
    client.close()

if __name__ == "__main__":
    asyncio.run(clear_db())
