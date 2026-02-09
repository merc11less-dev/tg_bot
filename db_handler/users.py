from sqlalchemy import Column, BigInteger, Integer, DateTime
from sqlalchemy.sql import func
from sqlalchemy.ext.asyncio import AsyncSession
from db_handler.database import Base, AsyncSessionLocal


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"comment": "Пользователи Telegram-бота"}

    telegram_id = Column(BigInteger, primary_key=True, nullable=False)
    budget = Column(Integer, default=0)
    sum_spend_month = Column(Integer, default=0)
    sum_spend_week = Column(Integer, default=0)
    sum_spend_day = Column(Integer, default=0)
    cash_balance_month = Column(Integer, default=0)
    cash_balance_week = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    @classmethod
    async def get_or_create(cls, telegram_id: int) -> "User":
        async with AsyncSessionLocal() as session:
            user = await session.get(cls, telegram_id)
            if not user:
                user = cls(telegram_id=telegram_id)
                session.add(user)
                await session.commit()
                await session.refresh(user)
            return user

    async def spend(self, amount: int):
        async with AsyncSessionLocal() as session:
            db_user = await session.get(User, self.telegram_id)
            if not db_user:
                db_user = User(telegram_id=self.telegram_id)
                session.add(db_user)

            db_user.sum_spend_day += amount
            db_user.sum_spend_week += amount
            db_user.sum_spend_month += amount
            db_user.cash_balance_week -= amount
            db_user.cash_balance_month -= amount

            await session.commit()
            await session.refresh(db_user)
            # обновляем текущий объект, если он есть
            self.sum_spend_day = db_user.sum_spend_day
            self.sum_spend_week = db_user.sum_spend_week
            self.sum_spend_month = db_user.sum_spend_month
            self.cash_balance_week = db_user.cash_balance_week
            self.cash_balance_month = db_user.cash_balance_month

    async def set_budget(self, amount: int):
        async with AsyncSessionLocal() as session:
            db_user = await session.get(User, self.telegram_id)
            if not db_user:
                db_user = User(telegram_id=self.telegram_id)
                session.add(db_user)

            db_user.budget = amount
            db_user.cash_balance_month = amount
            db_user.cash_balance_week = amount // 4
            db_user.sum_spend_day = 0
            db_user.sum_spend_week = 0
            db_user.sum_spend_month = 0

            await session.commit()
            await session.refresh(db_user)

            # синхронизируем текущий объект
            self.budget = db_user.budget
            self.cash_balance_month = db_user.cash_balance_month
            self.cash_balance_week = db_user.cash_balance_week
            self.sum_spend_day = db_user.sum_spend_day
            self.sum_spend_week = db_user.sum_spend_week
            self.sum_spend_month = db_user.sum_spend_month

    async def reset_day(self):
        async with AsyncSessionLocal() as session:
            db_user = await session.get(User, self.telegram_id)
            db_user.sum_spend_day = 0
            await session.commit()
            self.sum_spend_day = 0

    async def reset_week(self):
        async with AsyncSessionLocal() as session:
            db_user = await session.get(User, self.telegram_id)
            db_user.sum_spend_week = 0
            db_user.cash_balance_week = db_user.cash_balance_month // 4
            await session.commit()
            self.sum_spend_week = db_user.sum_spend_week
            self.cash_balance_week = db_user.cash_balance_week

    async def reset_month(self):
        async with AsyncSessionLocal() as session:
            db_user = await session.get(User, self.telegram_id)
            db_user.sum_spend_month = 0
            db_user.budget = 0
            db_user.cash_balance_month = 0
            db_user.cash_balance_week = 0
            await session.commit()
            self.sum_spend_month = 0
            self.budget = 0
            self.cash_balance_month = 0
            self.cash_balance_week = 0
