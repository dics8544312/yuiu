"""
Скрипт обновления зависимостей до последних версий
"""

import subprocess
import sys
from pathlib import Path


def update_dependencies():
    """Обновление всех зависимостей"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ Файл requirements.txt не найден!")
        return False
    
    print("=" * 60)
    print("🔄 ОБНОВЛЕНИЕ ЗАВИСИМОСТЕЙ")
    print("=" * 60)
    print()
    
    # Читаем текущие зависимости
    with open(requirements_file, 'r') as f:
        packages = [line.strip().split('==')[0] for line in f if line.strip() and not line.startswith('#')]
    
    print(f"📦 Найдено пакетов: {len(packages)}")
    print()
    
    # Обновляем pip
    print("⏳ Обновление pip...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
            stdout=subprocess.DEVNULL
        )
        print("✅ pip обновлён")
    except subprocess.CalledProcessError:
        print("⚠️  Не удалось обновить pip")
    print()
    
    # Обновляем каждый пакет
    print("⏳ Обновление пакетов...")
    updated = []
    failed = []
    
    for i, package in enumerate(packages, 1):
        print(f"   [{i}/{len(packages)}] {package}...", end=" ")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "--upgrade", package],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print("✅")
            updated.append(package)
        except subprocess.CalledProcessError:
            print("❌")
            failed.append(package)
    
    print()
    print("=" * 60)
    print(f"✅ Обновлено: {len(updated)}")
    print(f"❌ Ошибки: {len(failed)}")
    print("=" * 60)
    
    if failed:
        print("\n⚠️  Не удалось обновить:")
        for pkg in failed:
            print(f"   • {pkg}")
    
    print("\n💡 Чтобы сохранить новые версии:")
    print("   pip freeze > requirements.txt")
    print()
    
    return len(failed) == 0


if __name__ == "__main__":
    success = update_dependencies()
    sys.exit(0 if success else 1)
