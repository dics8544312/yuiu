"""
Тестовый скрипт для проверки работы бота
Запустите: python test_bot.py
"""

import asyncio
import sys


async def test_bot():
    """Тестирование бота"""
    print("=" * 60)
    print("🔍 ДИАГНОСТИКА БОТА")
    print("=" * 60)
    print()
    
    # 1. Проверка конфигурации
    print("1️⃣ Проверка конфигурации...")
    try:
        from config import settings
        print(f"   ✅ BOT_TOKEN: {'*' * 20}{settings.BOT_TOKEN[-10:] if len(settings.BOT_TOKEN) > 10 else '???'}")
        print(f"   ✅ ADMIN_IDS: {settings.admin_ids_list}")
        print(f"   ✅ OPENAI_API_KEY: {'*' * 20}{settings.OPENAI_API_KEY[-5:] if len(settings.OPENAI_API_KEY) > 5 else '???'}")
        print(f"   ✅ DB_HOST: {settings.DB_HOST}")
        print(f"   ✅ DB_NAME: {settings.DB_NAME}")
    except Exception as e:
        print(f"   ❌ Ошибка загрузки конфигурации: {e}")
        return False
    print()
    
    # 2. Проверка подключения к боту
    print("2️⃣ Проверка подключения к Telegram Bot API...")
    try:
        from aiogram import Bot
        from aiogram.client.default import DefaultBotProperties
        from aiogram.enums import ParseMode
        
        bot = Bot(
            token=settings.BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )
        
        me = await bot.get_me()
        print(f"   ✅ Бот подключен!")
        print(f"   📱 ID: {me.id}")
        print(f"   👤 Username: @{me.username}")
        print(f"   📝 Имя: {me.first_name}")
        print(f"   🤖 Это бот: {me.is_bot}")
        
        await bot.session.close()
    except Exception as e:
        print(f"   ❌ Ошибка подключения к боту: {e}")
        print()
        print("   💡 Проверьте:")
        print("      - BOT_TOKEN правильный")
        print("      - Интернет соединение работает")
        print("      - Бот не заблокирован")
        return False
    print()
    
    # 3. Проверка базы данных
    print("3️⃣ Проверка подключения к базе данных...")
    try:
        from database import async_session_maker
        from sqlalchemy import text
        
        async with async_session_maker() as session:
            result = await session.execute(text("SELECT 1"))
            result.scalar()
            print(f"   ✅ База данных подключена!")
            
            # Проверка таблиц
            result = await session.execute(text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            ))
            tables = [row[0] for row in result]
            print(f"   📊 Таблиц в БД: {len(tables)}")
            
            if tables:
                print(f"   📋 Таблицы: {', '.join(tables)}")
            else:
                print(f"   ⚠️  Таблицы не найдены! Запустите: python create_tables.py")
                
    except Exception as e:
        print(f"   ❌ Ошибка подключения к БД: {e}")
        print()
        print("   💡 Проверьте:")
        print("      - DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD")
        print("      - PostgreSQL запущен")
        print("      - Сетевые правила (firewall)")
        return False
    print()
    
    # 4. Проверка OpenAI
    print("4️⃣ Проверка OpenAI API...")
    try:
        from openai import AsyncOpenAI
        
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Простой тестовый запрос
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": "Привет! Скажи 'работаю'"}],
            max_tokens=10
        )
        
        answer = response.choices[0].message.content
        print(f"   ✅ OpenAI API работает!")
        print(f"   🤖 Модель: {settings.OPENAI_MODEL}")
        print(f"   💬 Ответ: {answer}")
        
    except Exception as e:
        print(f"   ⚠️  OpenAI API недоступен: {e}")
        print()
        print("   💡 Это не критично для запуска бота, но AI не будет работать")
        print("      Проверьте:")
        print("      - OPENAI_API_KEY правильный")
        print("      - Баланс OpenAI аккаунта")
    print()
    
    # 5. Тест отправки сообщения
    print("5️⃣ Тест отправки сообщения администратору...")
    try:
        from aiogram import Bot
        from aiogram.client.default import DefaultBotProperties
        from aiogram.enums import ParseMode
        
        bot = Bot(
            token=settings.BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )
        
        admin_id = settings.admin_ids_list[0]
        
        await bot.send_message(
            chat_id=admin_id,
            text="✅ <b>Тест успешен!</b>\n\n"
                 "Бот работает и может отправлять сообщения.\n\n"
                 "Если вы видите это сообщение, значит всё настроено правильно!"
        )
        
        print(f"   ✅ Сообщение отправлено администратору (ID: {admin_id})")
        print(f"   📱 Проверьте Telegram!")
        
        await bot.session.close()
        
    except Exception as e:
        print(f"   ❌ Не удалось отправить сообщение: {e}")
        print()
        print("   💡 Возможные причины:")
        print("      - Пользователь не начал диалог с ботом (/start)")
        print("      - Неправильный ADMIN_IDS")
        print("      - Бот заблокирован пользователем")
        return False
    print()
    
    print("=" * 60)
    print("✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!")
    print("=" * 60)
    print()
    print("🚀 Бот готов к работе. Попробуйте:")
    print("   1. Отправить /start боту в Telegram")
    print("   2. Проверить что бот отвечает")
    print()
    print("❓ Если бот всё равно не отвечает:")
    print("   1. Перезапустите бота")
    print("   2. Проверьте логи на BotHost")
    print("   3. Убедитесь что бот не запущен дважды")
    print()
    
    return True


if __name__ == "__main__":
    try:
        result = asyncio.run(test_bot())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Тест прерван пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
