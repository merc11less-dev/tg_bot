from aiohttp import web
from db_handler.users import User
import logging

logger = logging.getLogger(__name__)


async def get_user_id(request):
    """Получить user_id из заголовка запроса"""
    user_id = request.headers.get('X-Telegram-User-Id')

    if not user_id:
        raise web.HTTPUnauthorized(text='Missing X-Telegram-User-Id header')

    try:
        return int(user_id)
    except ValueError:
        raise web.HTTPBadRequest(text='Invalid user ID')


async def get_user(request):
    """Получить пользователя из БД"""
    user_id = await get_user_id(request)
    user = await User.get_or_create(user_id)
    return user


def json_response(data=None, status=200, message=None):
    """Утилита для JSON ответов"""
    if status >= 400:
        response_data = {
            'success': False,
            'error': message or str(data)
        }
    else:
        response_data = {
            'success': True,
            'data': data
        }
        if message:
            response_data['message'] = message

    return web.json_response(response_data, status=status)