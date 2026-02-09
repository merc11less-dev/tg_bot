from dataclasses import dataclass
from datetime import datetime
from aiogram.fsm.state import State, StatesGroup


class UserStates(StatesGroup):
    waiting_spend_amount = State()
    waiting_category = State()
    waiting_budget_amount = State()
