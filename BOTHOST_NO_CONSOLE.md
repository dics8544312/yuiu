# 🚫 BotHost без доступа к консоли

## Проблема: "Нет прав на использование сторонних команд"

Это нормально! Многие хостинги ограничивают доступ к консоли по соображениям безопасности.

---

## ✅ Решение 1: Встроенная диагностика через бота (рекомендуется)

Добавим команду `/diagnose` прямо в бота!

### Создайте файл для диагностики:

В файле `handlers/admin.py` добавьте:

```python
@router.message(Command("diagnose"))
async def cmd_diagnose(message: Message):
    """Диагностика бота"""
    if message.from_user.id not in settings.admin_ids_list:
        await message.answer("⛔ Эта команда только для администраторов")
        return
    
    result = []
    result.append("🔍 <b>ДИАГНОСТИКА БОТА</b>\n")
    
    # 1. Информация о боте
    try:
        bot_info = await message.bot.get_me()
        result.append(f"✅ <b>Бот подключен</b>")
        result.append(f"   ID: {bot_info.id}")
        result.append(f"   Username: @{bot_info.username}")
        result.append(f"   Имя: {bot_info.first_name}\n")
    except Exception as e:
        result.append(f"❌ Ошибка бота: {e}\n")
    
    # 2. База данных
    try:
        from sqlalchemy import text
        async with message.bot.get("db_session") as session:
            # Проверка подключения
            await session.execute(text("SELECT 1"))
            
            # Подсчет таблиц
            tables_result = await session.execute(text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            ))
            tables = [row[0] for row in tables_result]
            
            result.append(f"✅ <b>База данных</b>")
            result.append(f"   Таблиц: {len(tables)}")
            
            if tables:
                result.append(f"   Список: {', '.join(tables)}")
            
            # Подсчет пользователей
            try:
                users_result = await session.execute(text("SELECT COUNT(*) FROM users"))
                users_count = users_result.scalar()
                result.append(f"   Пользователей: {users_count}")
            except:
                result.append(f"   ⚠️ Таблица users не найдена")
            
            result.append("")
            
    except Exception as e:
        result.append(f"❌ <b>Ошибка БД:</b> {e}\n")
    
    # 3. OpenAI
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": "Скажи 'работаю'"}],
            max_tokens=5
        )
        
        result.append(f"✅ <b>OpenAI API</b>")
        result.append(f"   Модель: {settings.OPENAI_MODEL}")
        result.append(f"   Ответ: {response.choices[0].message.content}\n")
        
    except Exception as e:
        result.append(f"⚠️ <b>OpenAI:</b> {str(e)[:100]}\n")
    
    # 4. Конфигурация
    result.append(f"⚙️ <b>Конфигурация</b>")
    result.append(f"   Админов: {len(settings.admin_ids_list)}")
    result.append(f"   Debug: {settings.DEBUG}\n")
    
    # Итог
    result.append("=" * 30)
    result.append("\n💡 <b>Что дальше?</b>")
    result.append("Если всё ✅ - отправьте /start")
    result.append("Если есть ❌ - проверьте переменные окружения")
    
    await message.answer("\n".join(result))
```

### Как использовать:

1. **Push изменения в Git** (бот на BotHost обновится автоматически)
2. **Отправьте боту:** `/diagnose`
3. **Получите полный отчет!**

---

## ✅ Решение 2: Автоматическая инициализация БД при запуске

Измените `main.py` чтобы БД создавалась автоматически:

```python
async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    logger.info("Запуск бота...")
    
    try:
        # АВТОМАТИЧЕСКОЕ создание таблиц
        from database.database import Base, engine
        async with engine.begin() as conn:
            # Создать все таблицы если их нет
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("✅ Таблицы БД проверены/созданы")
        
        # Остальной код...
```

Теперь при каждом запуске бот сам создаст таблицы если их нет!

---

## ✅ Решение 3: Локальная диагностика с удаленной БД

Вы можете запустить диагностику на своем компьютере, подключившись к БД на BotHost!

### Шаг 1: Создайте `.env.bothost`

```env
# Скопируйте переменные из BotHost Environment Variables
BOT_TOKEN=ваш_токен_от_bothost
ADMIN_IDS=ваш_id

# ВАЖНО: переменные БД с BotHost!
DB_HOST=db.bothost.tech
DB_PORT=5432
DB_NAME=ваша_база_с_bothost
DB_USER=пользователь_с_bothost
DB_PASSWORD=пароль_с_bothost

OPENAI_API_KEY=ваш_ключ
OPENAI_MODEL=gpt-4o-mini
```

### Шаг 2: Запустите локально

```bash
# На вашем компьютере
python test_bot.py
```

Скрипт подключится к БД на BotHost и проверит всё!

---

## ✅ Решение 4: GitHub Actions для создания таблиц

Создайте файл `.github/workflows/init_db.yml`:

```yaml
name: Initialize Database

on:
  workflow_dispatch:  # Ручной запуск

jobs:
  init-db:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.12'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Create tables
      env:
        DB_HOST: ${{ secrets.DB_HOST }}
        DB_PORT: ${{ secrets.DB_PORT }}
        DB_NAME: ${{ secrets.DB_NAME }}
        DB_USER: ${{ secrets.DB_USER }}
        DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
        BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
        ADMIN_IDS: ${{ secrets.ADMIN_IDS }}
        OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
      run: |
        python create_tables.py
        python add_blocked_field.py
```

### Как использовать:

1. Добавьте секреты в GitHub (Settings → Secrets)
2. GitHub Actions → Initialize Database → Run workflow
3. Таблицы создадутся автоматически!

---

## ✅ Решение 5: Webhook для создания таблиц

Создайте endpoint в боте для инициализации:

```python
# В handlers/admin.py

@router.message(Command("init_db"))
async def cmd_init_db(message: Message):
    """Инициализация БД (только для администраторов)"""
    if message.from_user.id not in settings.admin_ids_list:
        return
    
    try:
        await message.answer("⏳ Создаю таблицы...")
        
        from database.database import Base, engine
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        await message.answer("✅ Таблицы созданы!")
        
        # Добавить поддержку блокировки
        try:
            from sqlalchemy import text
            from database import async_session_maker
            async with async_session_maker() as session:
                await session.execute(text(
                    "ALTER TABLE access_codes "
                    "ADD COLUMN IF NOT EXISTS is_blocked BOOLEAN DEFAULT FALSE, "
                    "ADD COLUMN IF NOT EXISTS code_name VARCHAR(100)"
                ))
                await session.commit()
            
            await message.answer("✅ Поле блокировки добавлено!")
        except Exception as e:
            await message.answer(f"⚠️ Блокировка: {e}")
            
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")
```

Теперь просто отправьте боту `/init_db`!

---

## 🎯 Рекомендуемая стратегия

### Комбинация решений:

1. **Добавьте `/diagnose`** - для проверки статуса (Решение 1)
2. **Добавьте `/init_db`** - для создания таблиц (Решение 5)
3. **Автосоздание при старте** - в main.py (Решение 2)

### Результат:

```
✅ Таблицы создаются автоматически при первом запуске
✅ Можно проверить статус командой /diagnose
✅ Можно пересоздать таблицы командой /init_db
✅ Не нужна консоль вообще!
```

---

## 📝 Готовый код для быстрой интеграции

Создайте файл `handlers/diagnostic.py`:

```python
"""
Диагностические команды для администраторов
"""

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import text

from config import settings

router = Router()


@router.message(Command("diagnose"))
async def cmd_diagnose(message: Message, session):
    """Полная диагностика бота"""
    if message.from_user.id not in settings.admin_ids_list:
        return
    
    result = ["🔍 <b>ДИАГНОСТИКА</b>\n"]
    
    # Бот
    try:
        me = await message.bot.get_me()
        result.append(f"✅ Бот: @{me.username}")
    except Exception as e:
        result.append(f"❌ Бот: {e}")
    
    # БД
    try:
        await session.execute(text("SELECT 1"))
        result.append(f"✅ База данных подключена")
        
        # Таблицы
        tables_result = await session.execute(text(
            "SELECT COUNT(*) FROM information_schema.tables "
            "WHERE table_schema = 'public'"
        ))
        tables_count = tables_result.scalar()
        result.append(f"   📊 Таблиц: {tables_count}")
        
        # Пользователи
        try:
            users_result = await session.execute(text("SELECT COUNT(*) FROM users"))
            users_count = users_result.scalar()
            result.append(f"   👥 Пользователей: {users_count}")
        except:
            result.append(f"   ⚠️ Таблица users не создана")
            result.append(f"   💡 Отправьте /init_db")
        
    except Exception as e:
        result.append(f"❌ БД: {e}")
    
    # OpenAI
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": "Привет"}],
            max_tokens=5
        )
        result.append(f"✅ OpenAI работает")
    except Exception as e:
        result.append(f"⚠️ OpenAI: {str(e)[:50]}")
    
    await message.answer("\n".join(result))


@router.message(Command("init_db"))
async def cmd_init_db(message: Message):
    """Создание всех таблиц БД"""
    if message.from_user.id not in settings.admin_ids_list:
        return
    
    await message.answer("⏳ Создаю таблицы...")
    
    try:
        from database.database import Base, engine
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        await message.answer("✅ <b>Таблицы созданы!</b>\n\nТеперь можно:\n1. Создать коды доступа\n2. Регистрировать пользователей")
        
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.message(Command("check_access"))
async def cmd_check_access(message: Message, session):
    """Проверка системы доступа"""
    if message.from_user.id not in settings.admin_ids_list:
        return
    
    try:
        # Проверка кодов доступа
        result = await session.execute(text("SELECT COUNT(*) FROM access_codes"))
        codes_count = result.scalar()
        
        # Проверка активных кодов
        result = await session.execute(text(
            "SELECT COUNT(*) FROM access_codes WHERE expires_at > NOW()"
        ))
        active_count = result.scalar()
        
        await message.answer(
            f"📊 <b>Система доступа</b>\n\n"
            f"Всего кодов: {codes_count}\n"
            f"Активных: {active_count}\n"
            f"Истекших: {codes_count - active_count}"
        )
        
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}\n\n💡 Возможно нужно запустить /init_db")
```

### Подключите роутер в `handlers/__init__.py`:

```python
from handlers.diagnostic import router as diagnostic_router

routers = [
    start_router,
    admin_router,
    student_router,
    parent_router,
    diagnostic_router,  # ← Добавьте эту строку
]
```

---

## 🚀 Автоматизация в main.py

Добавьте в начало функции `on_startup`:

```python
async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    logger.info("Запуск бота...")
    
    try:
        # АВТОСОЗДАНИЕ ТАБЛИЦ
        from database.database import Base, engine
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ Таблицы БД готовы")
        
        # АВТОДОБАВЛЕНИЕ ПОЛЕЙ БЛОКИРОВКИ
        try:
            from database import async_session_maker
            from sqlalchemy import text
            async with async_session_maker() as session:
                await session.execute(text(
                    "ALTER TABLE access_codes "
                    "ADD COLUMN IF NOT EXISTS is_blocked BOOLEAN DEFAULT FALSE, "
                    "ADD COLUMN IF NOT EXISTS code_name VARCHAR(100)"
                ))
                await session.commit()
            logger.info("✅ Поддержка блокировки готова")
        except Exception as e:
            logger.warning(f"Блокировка уже добавлена или ошибка: {e}")
        
        # Инициализация базы данных
        await init_db()
        # ... остальной код
```

---

## ✅ Итоговый чеклист

После внесения изменений:

- [ ] Добавлен `handlers/diagnostic.py`
- [ ] Роутер подключен в `handlers/__init__.py`
- [ ] Автосоздание таблиц добавлено в `main.py`
- [ ] Push в Git
- [ ] BotHost автоматически обновил бота
- [ ] Отправить боту `/diagnose` - проверка
- [ ] Если нужно: `/init_db` - создание таблиц
- [ ] Готово! 🎉

---

## 💡 Преимущества этого подхода

✅ Не нужна консоль  
✅ Всё через Telegram  
✅ Автоматическое создание таблиц  
✅ Диагностика в любой момент  
✅ Безопасно (только для админов)  
✅ Работает на любом хостинге  

---

**Это решение лучше консоли - всё в Telegram!** 🚀
