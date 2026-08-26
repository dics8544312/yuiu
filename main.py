"""
Главный файл бота
Инициализация и запуск
"""

if __name__ == "__main__":
    # КРИТИЧЕСКИ ВАЖНО: Настройка путей ДО любых импортов
    import sys
    import os
    
    # Получаем абсолютный путь к директории со скриптом
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Добавляем в начало sys.path
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    
    # Для BotHost
    if os.path.exists('/app') and '/app' not in sys.path:
        sys.path.insert(0, '/app')
    
    print(f"[INIT] Директория: {script_dir}")
    print(f"[INIT] Python path: {sys.path[0]}")
    
    # Проверка что папки существуют
    if os.path.exists(os.path.join(script_dir, 'database')):
        print(f"[OK] database найдена")
    else:
        print(f"[ERROR] database НЕ найдена!")
        print(f"[ERROR] Содержимое: {os.listdir(script_dir)[:10]}")

# Импорты
import sys
import os
import subprocess
from pathlib import Path

def install_dependencies():
    """Автоматическая установка зависимостей"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        return
    
    required = ['aiogram', 'sqlalchemy', 'asyncpg', 'openai', 'pydantic_settings']
    missing = []
    
    for package in required:
        try:
            __import__(package if package != 'pydantic_settings' else 'pydantic_settings')
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"📦 Установка {len(missing)} пакетов...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "-r", str(requirements_file), "-q"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("✅ Пакеты установлены")
        except:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
            ])

if __name__ == "__main__":
    install_dependencies()

# Импорты после установки
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ErrorEvent

from config import settings
from database_sqlite import init_db, close_db, async_session_maker, User, AccessCode, Task, Progress, Relation
from middlewares.db_middleware import DatabaseMiddleware
from middlewares.access_middleware import AccessMiddleware
from handlers.start import router as start_router
from handlers.admin import router as admin_router
from handlers.student import router as student_router
from handlers.parent import router as parent_router

routers = [start_router, admin_router, student_router, parent_router]

from utils.logger import setup_logger
from services.error_logger import init_error_logger

# Настройка логирования
logger = setup_logger()


async def send_backup_to_channel(bot: Bot):
    """Отправка бэкапа БД в канал"""
    from sqlalchemy import text
    from datetime import datetime
    from aiogram.types import BufferedInputFile
    from database import async_session_maker
    
    BACKUP_CHANNEL_ID = -1004318502148
    
    try:
        async with async_session_maker() as session:
            backup_content = []
            backup_content.append(f"-- Database Backup\n")
            backup_content.append(f"-- Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            tables_result = await session.execute(text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' ORDER BY table_name"
            ))
            tables = [row[0] for row in tables_result]
            
            for table in tables:
                backup_content.append(f"\n-- Table: {table}\n")
                
                data_result = await session.execute(text(f"SELECT * FROM {table}"))
                rows = data_result.fetchall()
                
                if rows:
                    for row in rows:
                        values = []
                        for val in row:
                            if val is None:
                                values.append("NULL")
                            elif isinstance(val, str):
                                values.append(f"'{val.replace(chr(39), chr(39)+chr(39))}'")
                            else:
                                values.append(str(val))
                        backup_content.append(f"INSERT INTO {table} VALUES ({', '.join(values)});\n")
            
            backup_text = "".join(backup_content)
            backup_file = BufferedInputFile(
                backup_text.encode('utf-8'),
                filename=f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
            )
            
            await bot.send_document(
                chat_id=BACKUP_CHANNEL_ID,
                document=backup_file,
                caption=f"📊 Auto Backup\n📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n📋 Таблиц: {len(tables)}"
            )
            logger.info("Бэкап отправлен")
    except Exception as e:
        logger.error(f"Ошибка бэкапа: {e}")


async def auto_backup_task(bot: Bot):
    """Автоматический бэкап каждые 6 часов"""
    while True:
        await asyncio.sleep(6 * 60 * 60)  # 6 часов
        await send_backup_to_channel(bot)


async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    logger.info("Запуск бота...")
    
    try:
        # Автоматическое создание таблиц
        from database.database import Base, engine
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Таблицы БД проверены/созданы")
        
        # Инициализация базы данных
        await init_db()
        logger.info("База данных инициализирована")
        
        # АВТОМАТИЧЕСКИЙ БЭКАП ПРИ ЗАПУСКЕ
        try:
            await send_backup_to_channel(bot)
            logger.info("Бэкап БД отправлен в канал")
        except Exception as e:
            logger.warning(f"Не удалось отправить бэкап: {e}")
        
        # Инициализация логгера ошибок
        init_error_logger(bot)
        if settings.ERROR_LOG_CHANNEL_ID:
            logger.info(f"Логирование ошибок в канал: {settings.ERROR_LOG_CHANNEL_ID}")
            # Тестовое сообщение
            try:
                await bot.send_message(
                    chat_id=settings.ERROR_LOG_CHANNEL_ID,
                    text="✅ <b>Бот запущен</b>\n\nСистема логирования ошибок активна.",
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.warning(f"Не удалось отправить тестовое сообщение в канал логов: {e}")
        else:
            logger.warning("Канал для логов ошибок не настроен (ERROR_LOG_CHANNEL_ID)")
        
        logger.info(f"Администраторы: {settings.admin_ids_list}")
        logger.info("Бот успешно запущен!")
    except Exception as e:
        logger.error(f"Ошибка при запуске: {e}")
        raise


async def on_shutdown():
    """Действия при остановке бота"""
    logger.info("Остановка бота...")
    
    try:
        # Закрытие соединения с БД
        await close_db()
        logger.info("Соединение с БД закрыто")
        logger.info("Бот остановлен")
    except Exception as e:
        logger.error(f"Ошибка при остановке: {e}")


async def error_handler(event: ErrorEvent):
    """Глобальный обработчик ошибок"""
    from services import log_error
    
    logger.error(f"Необработанная ошибка: {event.exception}", exc_info=True)
    
    # Получаем информацию о пользователе если возможно
    user_id = None
    username = None
    message_text = None
    
    try:
        if event.update.message:
            user_id = event.update.message.from_user.id
            username = event.update.message.from_user.username
            message_text = event.update.message.text or event.update.message.caption
        elif event.update.callback_query:
            user_id = event.update.callback_query.from_user.id
            username = event.update.callback_query.from_user.username
            message_text = f"Callback: {event.update.callback_query.data}"
    except:
        pass
    
    # Логируем в канал
    await log_error(
        error=event.exception,
        context="Глобальный обработчик ошибок",
        user_id=user_id,
        username=username,
        message_text=message_text
    )


async def main():
    """Главная функция"""
    try:
        # Инициализация бота и диспетчера
        bot = Bot(
            token=settings.BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )
        
        # Хранилище состояний FSM
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        
        # Регистрация глобального обработчика ошибок
        dp.errors.register(error_handler)
        
        # Регистрация middleware
        # DatabaseMiddleware должен быть первым чтобы добавить сессию
        dp.message.middleware(DatabaseMiddleware())
        dp.callback_query.middleware(DatabaseMiddleware())
        
        # AccessMiddleware проверяет доступ после того как сессия добавлена
        dp.message.middleware(AccessMiddleware())
        dp.callback_query.middleware(AccessMiddleware())
        
        # Регистрация роутеров
        for router in routers:
            dp.include_router(router)
        
        # Вызов функции startup
        await on_startup(bot)
        
        # Запуск автоматического бэкапа в фоне
        asyncio.create_task(auto_backup_task(bot))
        
        # Запуск polling
        logger.info("Бот начал получать обновления")
        try:
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
        finally:
            await on_shutdown()
            await bot.session.close()
    
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Неожиданная ошибка: {e}", exc_info=True)
        sys.exit(1)
