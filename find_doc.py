import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config.config import settings

async def find_doc():
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    target_id = "session_1777531936218_RMX3301"
    
    for db_name in ['edms', 'robotics_qc', 'test', 'xp_capture']:
        db = client[db_name]
        for coll in await db.list_collection_names():
            doc = await db[coll].find_one({"_id": target_id})
            if doc:
                print(f"FOUND DOCUMENT IN: {db_name}.{coll}")
                print(f"Sample data: qa_status={doc.get('qa_status')}, local_path={doc.get('local_path')}")
                return

    print("Document not found in any database.")
    client.close()

if __name__ == "__main__":
    asyncio.run(find_doc())
