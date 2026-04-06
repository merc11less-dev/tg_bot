from fastapi import FastAPI
from api.routers.budget import router as budget_router
from api.routers.categories import router as category_router
from api.routers.expenses import router as expenses_router
from api.routers.reset import router as reset_router


app = FastAPI(
    title="Bot API",
    description="API для Telegram-бота",
    version="0.1.0",
)

app.include_router(budget_router)
app.include_router(category_router)
app.include_router(expenses_router)
app.include_router(reset_router)

@app.get("/")
async def root():
    return {"message": "Bot is running", "status": "ok"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "bot-api"}