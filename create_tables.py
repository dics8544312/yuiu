"""
Скрипт для создания таблиц в базе данных напрямую через SQL
"""
import asyncio
import asyncpg
from config import settings


async def create_tables():
    """Создает все таблицы в правильном порядке"""
    
    # Подключение к PostgreSQL для создания базы данных
    conn = await asyncpg.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        database='postgres'  # Подключаемся к системной БД
    )
    
    try:
        # Проверяем существует ли база данных
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1",
            settings.DB_NAME
        )
        
        if exists:
            print(f"База данных {settings.DB_NAME} уже существует")
        else:
            # Создаем базу данных
            await conn.execute(f'CREATE DATABASE {settings.DB_NAME}')
            print(f"✅ База данных {settings.DB_NAME} создана")
    finally:
        await conn.close()
    
    # Подключаемся к нашей базе данных
    conn = await asyncpg.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        database=settings.DB_NAME
    )
    
    try:
        # Создаем таблицы в правильном порядке
        
        # 1. Таблица users (главная таблица, без внешних ключей)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE NOT NULL,
                username VARCHAR(255),
                first_name VARCHAR(255),
                last_name VARCHAR(255),
                role VARCHAR(50),
                class_number INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ Таблица users создана")
        
        # 2. Таблица access_codes (зависит от users)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS access_codes (
                id SERIAL PRIMARY KEY,
                code VARCHAR(50) UNIQUE NOT NULL,
                duration_days INTEGER NOT NULL,
                created_by BIGINT NOT NULL,
                activated_by BIGINT REFERENCES users(telegram_id),
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                activated_at TIMESTAMP,
                expires_at TIMESTAMP
            )
        """)
        print("✅ Таблица access_codes создана")
        
        # 3. Таблица tasks (зависит от users)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                user_id BIGINT REFERENCES users(telegram_id) NOT NULL,
                task_text TEXT NOT NULL,
                topic VARCHAR(255),
                difficulty VARCHAR(50),
                student_answer TEXT,
                is_correct BOOLEAN,
                ai_explanation TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            )
        """)
        print("✅ Таблица tasks создана")
        
        # 4. Таблица progress (зависит от users)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                id SERIAL PRIMARY KEY,
                user_id BIGINT UNIQUE REFERENCES users(telegram_id) NOT NULL,
                total_tasks INTEGER DEFAULT 0,
                solved_tasks INTEGER DEFAULT 0,
                correct_answers INTEGER DEFAULT 0,
                mistakes INTEGER DEFAULT 0,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ Таблица progress создана")
        
        # 5. Таблица parent_child (зависит от users)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS parent_child (
                id SERIAL PRIMARY KEY,
                parent_id BIGINT REFERENCES users(telegram_id) NOT NULL,
                child_id BIGINT REFERENCES users(telegram_id) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(parent_id, child_id)
            )
        """)
        print("✅ Таблица parent_child создана")
        
        print("\n🎉 ВСЕ ТАБЛИЦЫ УСПЕШНО СОЗДАНЫ!")
        
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(create_tables())
