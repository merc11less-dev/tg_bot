from fastapi import Request, HTTPException, Depends
from starlette import status

from db_handler.users import User
import logging

logger = logging.getLogger(__name__)

async def get_user_id(request: Request) -> int:
    user_id = request.headers.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code = 401,
            detail = "Missing 'user_id' header",
        )

    try:
        return int(user_id)
    except ValueError:
        raise HTTPException(
            status_code = 400,
            detail = "Invalid 'user_id' format",
        )


async def get_current_user(user_id: int = Depends(get_user_id)) -> User:
    user = await User.get_or_create(user_id)
    return user