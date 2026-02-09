# db_handler/categories.py
from sqlalchemy import Column, Integer, BigInteger, String, DateTime, ForeignKey, UniqueConstraint, select
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db_handler.database import Base, AsyncSessionLocal
from db_handler.users import User


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = (UniqueConstraint("user_id", "category"), {"comment": "Категории расходов"})

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"), nullable=False)
    category = Column(String(128), nullable=False)
    amount = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship(User, backref="categories")

    @classmethod
    async def add_spend(cls, user_id: int, category: str, amount: int):
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(cls).where(cls.user_id == user_id, cls.category == category))
            obj = result.scalar()
            if obj:
                obj.amount += amount
            else:
                obj = cls(user_id=user_id, category=category, amount=amount)
                session.add(obj)
            await session.commit()
            if obj:
                await session.refresh(obj)

    @classmethod
    async def get_stats(cls, user_id: int) -> dict[str, int]:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(cls).where(cls.user_id == user_id))
            rows = result.scalars().all()
            return {row.category: row.amount for row in rows}
