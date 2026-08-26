"""
Скрипт проверки окружения перед развертыванием
Проверяет наличие всех необходимых переменных и корректность настроек
"""

import sys
import os
from pathlib import Path

def check_env_file():
    """Проверка наличия .env файла"""
    if not Path(".env").exists():
        print("❌ Файл .env не найден!")
        print("   Скопируйте .env.example в .env и заполните переменные:")
        print("   copy .env.example .env  (Windows)")
        print("   cp .env.example .env    (Linux/Mac)")
        return False
    print("✅ Файл .env найден")
    return True


def check_required_vars():
    """Проверка обязательных переменных"""
    required_vars = [
        "BOT_TOKEN",
        "ADMIN_IDS",
        "OPENAI_API_KEY"
    ]
    
    # Попытка загрузить .env
    from dotenv import load_dotenv
    load_dotenv()
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value == f"your_{var.lower()}_here":
            missing_vars.append(var)
            print(f"❌ Переменная {var} не настроена")
        else:
            print(f"✅ Переменная {var} настроена")
    
    return len(missing_vars) == 0


def check_database_vars():
    """Проверка переменных базы данных"""
    db_vars = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    railway_vars = ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"]
    heroku_vars = ["DATABASE_URL"]
    
    # Проверяем есть ли хотя бы один набор переменных
    has_standard = all(os.getenv(var) for var in db_vars if var != "DB_PASSWORD") and os.getenv("DB_PASSWORD", "") != "your_password_here"
    has_railway = any(os.getenv(var) for var in railway_vars)
    has_heroku = bool(os.getenv("DATABASE_URL"))
    
    if has_standard or has_railway or has_heroku:
        if has_standard:
            print("✅ Стандартные переменные БД настроены")
        if has_railway:
            print("✅ Railway переменные БД найдены")
        if has_heroku:
            print("✅ Heroku DATABASE_URL найден")
        return True
    else:
        print("❌ Переменные базы данных не настроены")
        print("   Настройте либо DB_*, либо PG*, либо DATABASE_URL")
        return False


def check_python_version():
    """Проверка версии Python"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 12:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"⚠️  Python {version.major}.{version.minor}.{version.micro}")
        print("   Рекомендуется Python 3.12+")
        return True  # Не критично


def check_dependencies():
    """Проверка зависимостей"""
    try:
        import aiogram
        print(f"✅ aiogram {aiogram.__version__}")
    except ImportError:
        print("❌ aiogram не установлен")
        return False
    
    try:
        import sqlalchemy
        print(f"✅ sqlalchemy {sqlalchemy.__version__}")
    except ImportError:
        print("❌ sqlalchemy не установлен")
        return False
    
    try:
        import openai
        print(f"✅ openai {openai.__version__}")
    except ImportError:
        print("❌ openai не установлен")
        return False
    
    return True


def check_config():
    """Проверка загрузки конфигурации"""
    try:
        from config import settings
        print("✅ Конфигурация загружена")
        
        # Проверяем database_url
        if settings.database_url:
            print(f"✅ Database URL сформирован")
        
        # Проверяем admin_ids
        if settings.admin_ids_list:
            print(f"✅ Администраторы: {len(settings.admin_ids_list)} ID")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка загрузки конфигурации: {e}")
        return False


def main():
    """Основная функция проверки"""
    print("=" * 60)
    print("ПРОВЕРКА ОКРУЖЕНИЯ ПЕРЕД РАЗВЕРТЫВАНИЕМ")
    print("=" * 60)
    print()
    
    checks = [
        ("Python версия", check_python_version),
        (".env файл", check_env_file),
        ("Обязательные переменные", check_required_vars),
        ("Переменные БД", check_database_vars),
        ("Python зависимости", check_dependencies),
        ("Конфигурация", check_config),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n--- Проверка: {name} ---")
        try:
            result = check_func()
            results.append(result)
        except Exception as e:
            print(f"❌ Ошибка при проверке: {e}")
            results.append(False)
    
    print()
    print("=" * 60)
    
    if all(results):
        print("✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!")
        print()
        print("Бот готов к развертыванию.")
        print()
        print("Следующие шаги:")
        print("1. Загрузите код на GitHub")
        print("2. Подключите репозиторий к BotHost")
        print("3. Настройте переменные окружения в панели BotHost")
        print("4. Разверните бота")
        print("5. Запустите: python create_tables.py")
        print()
        return 0
    else:
        print("❌ НЕКОТОРЫЕ ПРОВЕРКИ НЕ ПРОЙДЕНЫ")
        print()
        print("Исправьте указанные проблемы перед развертыванием.")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
