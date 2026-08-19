from .config import settings
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# create the sqldb model..
engine = create_async_engine(settings.database_url, connect_args={"check_same_thread":False},)

sessionLocal = async_sessionmaker(autoflush=False, bind=engine, class_=AsyncSession, expire_on_commit=False )# expire_on_commit//required only for the async opperations where expired objects are used by the sql lazy loading but lazy loading is not possible in async operation.

class Base(DeclarativeBase):
    pass

# It provides the session to our routes..
async def get_db():
    async with sessionLocal() as session: # async generator
        yield session

async def session_start():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def startup():
    await session_start()
