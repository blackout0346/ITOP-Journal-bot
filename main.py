import asyncio

from telebot.async_telebot import AsyncTeleBot
from telebot.asyncio_filters import StateFilter
from telebot.asyncio_storage import StateMemoryStorage

from config import load_config
from Controllers import (
    AuthController,
    HomeworkController,
    ProfileController,
    ScheduleController,
)
from Services import (
    HomeworkService,
    ProfileService,
    RatingService,
    ScheduleService,
    SessionService,
)
from View import register_views


async def main() -> None:
    cfg = load_config()
    if not cfg.bot_token:
        raise RuntimeError("Не задан токен бота. Установите переменную окружения BOT_TOKEN.")

    bot = AsyncTeleBot(cfg.bot_token, state_storage=StateMemoryStorage())
    bot.add_custom_filter(StateFilter(bot))

    # 1. Инициализируем Services (бизнес-логика и сессии студентов)
    session_service = SessionService()
    profile_service = ProfileService(session_service)
    schedule_service = ScheduleService(session_service)
    homework_service = HomeworkService(session_service)
    rating_service = RatingService(session_service)

    # 2. Инициализируем Controllers
    auth_controller = AuthController(session_service, profile_service)
    profile_controller = ProfileController(profile_service, rating_service)
    schedule_controller = ScheduleController(schedule_service)
    homework_controller = HomeworkController(homework_service)

    # 3. Регистрируем Views в боте
    register_views(
        bot=bot,
        auth_controller=auth_controller,
        profile_controller=profile_controller,
        schedule_controller=schedule_controller,
        homework_controller=homework_controller,
    )

    try:
        await bot.infinity_polling()
    finally:
        await session_service.close_all()


if __name__ == "__main__":
    asyncio.run(main())
