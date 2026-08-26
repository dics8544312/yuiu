# Руководство по миграции: Система блокировки пользователей

## 📋 Обзор

Добавлена система блокировки пользователей с новыми полями в таблице `access_codes`:
- `is_blocked` - флаг блокировки пользователя
- `code_name` - человекочитаемое название кода доступа

## 🔄 Миграция базы данных

### Автоматическая миграция (рекомендуется)

Запустите скрипт миграции:

```powershell
python add_blocked_field.py
```

Скрипт добавит поля `is_blocked` и `code_name` в таблицу `access_codes`.

### Ручная миграция (альтернативный метод)

Если автоматическая миграция не сработала, выполните SQL-запрос:

```sql
-- Подключитесь к базе данных
psql -U postgres -d math_tutor

-- Добавьте поля
ALTER TABLE access_codes 
ADD COLUMN IF NOT EXISTS is_blocked BOOLEAN DEFAULT FALSE,
ADD COLUMN IF NOT EXISTS code_name VARCHAR(100);

-- Проверьте результат
\d access_codes
```

## ⚠️ Важно: Обратная совместимость

Бот работает **БЕЗ** миграции! Система автоматически определяет наличие новых полей в БД:

### Поведение без миграции:
- ✅ Поиск пользователей работает
- ✅ Выдача доступа работает  
- ✅ Статистика работает
- ❌ Блокировка НЕ доступна (кнопка "Заблокировать" не будет работать)

### Поведение после миграции:
- ✅ Поиск пользователей работает
- ✅ Выдача доступа работает
- ✅ Статистика работает
- ✅ Блокировка РАБОТАЕТ полностью

## 🛠️ Технические детали

### Как это работает?

В `services/access_service.py` используется механизм try-catch:

```python
try:
    # Пробуем запрос с is_blocked
    result = await session.execute(
        select(AccessCode).where(
            AccessCode.is_blocked == False
        )
    )
    return result.scalar_one_or_none()
except Exception as e:
    # Если поле не существует - откатываем транзакцию
    if 'column' in str(e).lower() and 'is_blocked' in str(e).lower():
        await session.rollback()
        # Запрос без is_blocked
        result = await session.execute(
            select(AccessCode)
        )
        return result.scalar_one_or_none()
    else:
        raise
```

### Защита от ошибок транзакций

Когда SQL запрос пытается обратиться к несуществующей колонке `is_blocked`:
1. PostgreSQL выбрасывает ошибку
2. Транзакция переходит в состояние "failed"
3. Система ловит ошибку и откатывает транзакцию через `await session.rollback()`
4. Выполняется резервный запрос без поля `is_blocked`
5. Работа продолжается нормально

## 📝 Функционал блокировки

### После миграции доступно:

**Для администратора:**
1. Поиск пользователя через админ-панель
2. Кнопка "🚫 Заблокировать"
3. Пользователь немедленно теряет доступ

**Для заблокированного пользователя:**
- При попытке использования бота получает сообщение:
```
⛔ Доступ заблокирован

Ваш доступ к боту был заблокирован администратором.

Для получения информации обратитесь к администратору бота.

График работы поддержки:
Понедельник - Пятница: 15:00 - 21:00
```

## 🔍 Проверка статуса миграции

### Проверка через Python:

```python
import asyncio
from sqlalchemy import text
from database.database import async_session_maker

async def check_migration():
    async with async_session_maker() as session:
        result = await session.execute(
            text("SELECT column_name FROM information_schema.columns "
                 "WHERE table_name = 'access_codes'")
        )
        columns = [row[0] for row in result]
        
        print("Колонки в таблице access_codes:")
        for col in columns:
            print(f"  - {col}")
        
        if 'is_blocked' in columns:
            print("\n✅ Миграция выполнена!")
        else:
            print("\n❌ Миграция НЕ выполнена")

asyncio.run(check_migration())
```

### Проверка через psql:

```sql
-- Проверка структуры таблицы
\d access_codes

-- Должно быть видно:
-- is_blocked | boolean | | default false
-- code_name  | character varying(100) |
```

## 📊 API изменения

### Новые методы в AccessService:

```python
# Проверка с учетом блокировки
has_access, reason = await AccessService.check_user_access(session, telegram_id)
# reason может быть: None, "expired", "blocked"

# Блокировка пользователя
success = await AccessService.block_user_access(session, telegram_id)

# Разблокировка
success = await AccessService.unblock_user_access(session, telegram_id)
```

### Изменения в middleware:

```python
# access_middleware.py теперь различает причины отсутствия доступа:
if reason == "blocked":
    await message.answer("⛔ Доступ заблокирован...")
elif reason == "expired":
    await message.answer("⏰ Доступ истёк...")
```

## 🚀 Запуск после изменений

1. **Остановите бота** (если запущен)
2. **Запустите миграцию** (опционально):
   ```powershell
   python add_blocked_field.py
   ```
3. **Запустите бота**:
   ```powershell
   python main.py
   ```

Бот работает в любом случае! Миграция нужна только для включения функции блокировки.

## ⚡ Быстрый старт

Если не хотите разбираться:

```powershell
# 1. Запустите миграцию
python add_blocked_field.py

# 2. Запустите бота
python main.py
```

Готово! Функция блокировки активирована.

## 🔗 Связанные файлы

- `add_blocked_field.py` - скрипт миграции
- `models/access_code.py` - модель с новыми полями
- `services/access_service.py` - логика проверки доступа
- `middlewares/access_middleware.py` - проверка доступа перед обработкой
- `handlers/admin_additions.py` - обработчик кнопки "Заблокировать"

---

**Вопросы?** Создайте issue в репозитории.
