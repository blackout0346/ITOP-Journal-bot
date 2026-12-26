import asyncio
import contextlib
import logging

from telebot.async_telebot import AsyncTeleBot
from telebot.asyncio_filters import StateFilter
from telebot.asyncio_storage import StateMemoryStorage

from config import load_config
from Middleware import ErrorHandlingMiddleware
from store import CredentialsStore, PostgresDatabase
from Controllers import (
    AcademicController,
    AuthController,
    HomeworkController,
    NotificationController,
    ProfileController,
    ScheduleController,
    SectionsController,
)
from Services import (
    ContactsService,
    CountService,
    FeedbackService,
    HomeworkService,
    LibraryService,
    MetricsService,
    NewsService,
    PaymentService,
    PortfolioService,
    ProfileService,
    PublicFilesService,
    RatingService,
    RedisCacheService,
    ScheduleMonitorService,
    ScheduleService,
    SessionService,
    SignalService,
)
from View import register_views, setup_bot_commands
from View.keyboards import is_https_url
from WebApp import MiniAppServer, start_webapp_server

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def main() -> None:
    cfg = load_config()
    if not cfg.bot_token:
        raise RuntimeError("Не задан токен бота. Установите переменную окружения BOT_TOKEN.")

    bot = AsyncTeleBot(
        cfg.bot_token,
        parse_mode="HTML",
        state_storage=StateMemoryStorage(),
    )
    bot.add_custom_filter(StateFilter(bot))
    bot.setup_middleware(ErrorHandlingMiddleware(bot))


    cache_service = RedisCacheService(
        redis_url=cfg.redis_url,
        enabled=cfg.redis_enabled,
        ttl_schedule=cfg.cache_ttl_schedule,
        ttl_rating=cfg.cache_ttl_rating,
        ttl_profile=cfg.cache_ttl_profile,
        ttl_get=cfg.cache_ttl_get,
        ttl_session=cfg.cache_ttl_session,
    )
    if cache_service.enabled:
        if await cache_service.ping():
            logger.info("Redis кэш подключён: %s", cfg.redis_url)
        else:
            logger.warning("Redis недоступен (%s) — бот работает без кэширования.", cfg.redis_url)
    else:
        logger.info("Redis кэширование отключено конфигурацией.")

    postgres_db = PostgresDatabase(dsn=cfg.postgres_dsn, enabled=cfg.postgres_enabled)
    if postgres_db.enabled:
        if await postgres_db.connect():
            logger.info("PostgreSQL подключён, схема инициализирована.")
        else:
            logger.warning("PostgreSQL недоступен — автосохранение учётных данных отключено.")
    else:
        logger.info("PostgreSQL отключён конфигурацией.")

    credentials_store = CredentialsStore(postgres_db, cfg.credentials_secret_key)

    session_service = SessionService(
        cache=cache_service,
        credentials_store=credentials_store,
    )
    profile_service = ProfileService(session_service, cache=cache_service)
    schedule_service = ScheduleService(session_service, cache=cache_service)
    homework_service = HomeworkService(session_service)
    metrics_service = MetricsService(session_service)
    rating_service = RatingService(session_service, cache=cache_service)
    count_service = CountService(session_service)
    library_service = LibraryService(session_service)
    payment_service = PaymentService(session_service)
    portfolio_service = PortfolioService(session_service)
    contacts_service = ContactsService(session_service)
    feedback_service = FeedbackService(session_service)
    news_service = NewsService(session_service)
    signal_service = SignalService(session_service)
    public_files_service = PublicFilesService(session_service)
    monitor_service = ScheduleMonitorService(session_service, schedule_service, cache=cache_service)

    restored_sessions = await session_service.restore_sessions()
    restored_subs = await monitor_service.restore_subscriptions()
    if restored_sessions or restored_subs:
        logger.info(
            "Восстановлено: %s сессий, %s подписок на уведомления.",
            restored_sessions,
            restored_subs,
        )

    # 2. Инициализируем Controllers
    auth_controller = AuthController(session_service, profile_service, monitor_service)
    profile_controller = ProfileController(profile_service, rating_service)
    schedule_controller = ScheduleController(schedule_service)
    homework_controller = HomeworkController(homework_service)
    academic_controller = AcademicController(metrics_service, rating_service, count_service)
    sections_controller = SectionsController(
        sessions=session_service,
        profiles=profile_service,
        schedule=schedule_service,
        homeworks=homework_service,
        metrics=metrics_service,
        rating=rating_service,
        counts=count_service,
        library=library_service,
        payment=payment_service,
        portfolio=portfolio_service,
        contacts=contacts_service,
        feedback=feedback_service,
        news=news_service,
        signal=signal_service,
        public_files=public_files_service,
    )
    notification_controller = NotificationController(
        monitor_service,
        interval_seconds=cfg.schedule_check_interval,
    )


    mini_app = MiniAppServer(
        bot_token=cfg.bot_token,
        sessions=session_service,
        profiles=profile_service,
        schedule=schedule_service,
        homeworks=homework_service,
        metrics=metrics_service,
        rating=rating_service,
        counts=count_service,
        monitor=monitor_service,
        sections=sections_controller,
        public_files=public_files_service,
        dev_user_id=cfg.webapp_dev_user_id,
        channel_url=cfg.channel_url,
    )
    webapp_runner = await start_webapp_server(mini_app, cfg.webapp_host, cfg.webapp_port)
    if is_https_url(cfg.webapp_url):
        logger.info("Mini App сервер: http://%s:%s (URL: %s)", cfg.webapp_host, cfg.webapp_port, cfg.webapp_url)
    else:
        logger.info(
            "Mini App сервер запущен на http://127.0.0.1:%s "
            "(для кнопки в Telegram задайте HTTPS-адрес в WEBAPP_URL в .env)",
            cfg.webapp_port,
        )


    register_views(
        bot=bot,
        auth_controller=auth_controller,
        profile_controller=profile_controller,
        schedule_controller=schedule_controller,
        homework_controller=homework_controller,
        notification_controller=notification_controller,
        academic_controller=academic_controller,
        sections_controller=sections_controller,
        webapp_url=cfg.webapp_url,
        webapp_port=cfg.webapp_port,
        channel_url=cfg.channel_url,
    )
    await setup_bot_commands(bot, webapp_url=cfg.webapp_url)


    logger.info("Бот запущен (polling)...")
    monitor_task = asyncio.create_task(notification_controller.run_polling_loop(bot))
    try:
        await bot.infinity_polling()
    finally:
        monitor_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await monitor_task
        await webapp_runner.cleanup()
        await session_service.close_all()
        await cache_service.close()
        await postgres_db.close()


if __name__ == "__main__":
    asyncio.run(main())
