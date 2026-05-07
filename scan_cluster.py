import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config.config import settings

async def explore_dbs():
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    dbs = await client.list_database_names()
    print(f"Databases in cluster: {dbs}")
    
    for db_name in dbs:
        if db_name in ['admin', 'local', 'config']:
            continue
        db = client[db_name]
        colls = await db.list_collection_names()
        print(f"DB: {db_name} | Collections: {colls}")
        for coll in colls:
            count = await db[coll].count_documents({})
            if count > 0:
                sample = await db[coll].find_one({})
                if "_id" in sample and isinstance(sample["_id"], str) and sample["_id"].startswith("session"):
                    print(f"  *** FOUND Potential Target: {db_name}.{coll} ({count} docs)")
                    print(f"  Sample _id: {sample['_id']}")

    client.close()

if __name__ == "__main__":
    asyncio.run(explore_dbs())
