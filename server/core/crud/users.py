from sqlalchemy.ext.asyncio import AsyncSession
from core.models import User
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
import traceback
from sqlalchemy import text 

async def create_or_update_user(session: AsyncSession, login: str, credentials_base64: str, token: str):
    try:
        print("[DEBUG] Ищем пользователя...")
        user = await session.scalar(select(User).where(User.login == login))
        print(f"[DEBUG] Пользователь найден: {user}")

        if user:
            print(f"[DEBUG] Обновляем токен для пользователя id={user.id}")
            user.current_token = token
            user.credentials_base64 = credentials_base64
        else:
            print("[DEBUG] Создаем нового пользователя")
            user = User(login=login, credentials_base64=credentials_base64, current_token=token)
            session.add(user)
            print(f"[DEBUG] Новый пользователь добавлен: {user}")

        print("[DEBUG] Коммитим изменения...")
        await session.commit()
        print(f"[DEBUG] Коммит завершен. id={user.id}")
        return user

    except Exception as e:
        print(f"[ERROR] CRUD failed: {e}")
        traceback.print_exc()  # ← покажет точное место ошибки
        raise

async def get_id_user(session: AsyncSession, login: str) -> int | None:
    try:
        result = await session.execute(
            select(User.id).where(User.login == login)
        )
        user_id = result.scalar_one_or_none()  # вернёт id или None
        return user_id
    except SQLAlchemyError as e:
        print(f"[ERROR] Failed to get user id: {e}")
        traceback.print_exc()
        return None
    
async def get_user(session: AsyncSession, user_id: int) -> int | None:
    try:
        result = await session.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()  # вернёт id или None
        return user
    except SQLAlchemyError as e:
        print(f"[ERROR] Failed to get user: {e}")
        traceback.print_exc()
        return None