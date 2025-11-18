import os
import datetime

from sqlalchemy import Integer, String, DateTime, func, ForeignKey
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column, relationship

POSTGRES_USER = os.getenv("POSTGRES_USER", "app")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secret")
POSTGRES_DB = os.getenv("POSTGRES_DB", "app")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5431")

POSTGRES_DSN = (
    f"postgresql+asyncpg://"
    f"{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/"
    f"{POSTGRES_DB}"
)

engine = create_async_engine(POSTGRES_DSN)
Session = async_sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase, AsyncAttrs):
    @property
    def id_dict(self):
        return {"id": self.id}

class User(Base):
    __tablename__ = 'ad_users'
    id: MappedColumn[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: MappedColumn[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    password: MappedColumn[str] = mapped_column(String(60), nullable=False)
    email: MappedColumn[str] = mapped_column(String(50), nullable=False, index=True)
    creation_time: MappedColumn[datetime.datetime] = mapped_column(DateTime, server_default=func.now())
    ad: MappedColumn[list["Ad"]] = relationship("Ad", back_populates="author", cascade="all, delete")

    @property
    def ad_users_json(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "creation_time": int(self.creation_time.timestamp()),
        }

class Ad(Base):
    __tablename__ = 'ads'

    id: MappedColumn[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    header: MappedColumn[str] = mapped_column(String(100), nullable=False, index=True)
    description: MappedColumn[str] = mapped_column(String(500))
    creation_time: MappedColumn[datetime.datetime] = mapped_column(DateTime, server_default=func.now())
    user_id: MappedColumn[int] = mapped_column(Integer, ForeignKey("ad_users.id"), nullable=False)
    author: MappedColumn[User] = relationship("User", back_populates="ad")

    @property
    def ads_json(self):
        return {
            'id': self.id,
            'header': self.header,
            'description': self.description,
            'creation_time': int(self.creation_time.timestamp()),
            'user_id': self.user_id
        }

async def drop_db_table():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

async def init_orm():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def close_orm():
    await engine.dispose()