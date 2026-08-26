"""
Скрипт миграции: добавление поля is_blocked и code_name в таблицу access_codes
Запустите этот скрипт ОДИН РАЗ для обновления существующей базы данных
"""

import asyncio
from sqlalchemy import text
from database.database import engine


async def add_blocked_field():
    """Добавляет поля is_blocked и code_name в таблицу access_codes"""
    
    async with engine.begin() as conn:
        # Проверяем есть ли уже поле is_blocked
        check_blocked = await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name='access_codes' AND column_name='is_blocked'"
        ))
        
        if not check_blocked.fetchone():
            print("Добавляем поле is_blocked...")
            await conn.execute(text(
                "ALTER TABLE access_codes "
                "ADD COLUMN is_blocked BOOLEAN NOT NULL DEFAULT FALSE"
            ))
            print("✅ Поле is_blocked добавлено")
        else:
            print("ℹ️  Поле is_blocked уже существует")
        
        # Проверяем есть ли уже поле code_name
        check_name = await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name='access_codes' AND column_name='code_name'"
        ))
        
        if not check_name.fetchone():
            print("Добавляем поле code_name...")
            await conn.execute(text(
                "ALTER TABLE access_codes "
                "ADD COLUMN code_name VARCHAR(100)"
            ))
            print("✅ Поле code_name добавлено")
        else:
            print("ℹ️  Поле code_name уже существует")
        
        print("\n✅ Миграция завершена успешно!")


if __name__ == "__main__":
    print("=" * 60)
    print("МИГРАЦИЯ: Добавление полей is_blocked и code_name")
    print("=" * 60)
    print()
    
    asyncio.run(add_blocked_field())
    
    print()
    print("=" * 60)
    print("Теперь можете запустить бота: python main.py")
    print("=" * 60)
