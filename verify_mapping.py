import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config.config import settings
import os
from pathlib import Path

async def verify_paths():
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.DB_NAME]
    
    cursor = db.sessions.find({"qa_status": "Fail"}).limit(10)
    async for doc in cursor:
        db_path = doc.get("local_path")
        if not db_path: continue
        
        # Mapping logic
        mapped = db_path.replace("/mnt/storage/", "/home/simpel/QC_PIPELINE/eval_pipeline_v3/nas_mount/")
        mapped = mapped.replace("xp-capture-stagging", "xp-capture-staging")
        
        exists = os.path.exists(mapped)
        print(f"DB Path: {db_path} | Mapped: {mapped} | Exists: {exists}")

    client.close()

if __name__ == "__main__":
    asyncio.run(verify_paths())
