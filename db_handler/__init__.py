import asyncio
from db_handler.database import Base, engine
from db_handler.users import User
from db_handler.categories import Category

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    asyncio.run(init_db())