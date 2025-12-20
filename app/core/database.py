from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase,sessionmaker
from app.core.config import DATABASE_URL

engine = create_async_engine(
    DATABASE_URL.replace("psycopg2", "asyncpg"),
    echo=True
)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)
