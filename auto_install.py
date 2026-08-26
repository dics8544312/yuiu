"""
Скрипт автоматической установки зависимостей
Можно использовать отдельно или он вызывается из main.py
"""

import subprocess
import sys
import os
from pathlib import Path


def check_pip():
    """Проверка наличия pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "--version"], 
                            stdout=subprocess.DEVNULL, 
                            stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False


def install_pip():
    """Установка pip если отсутствует"""
    print("📦 pip не найден, попытка установки...")
    
    try:
        # Скачиваем get-pip.py
        import urllib.request
        get_pip_url = "https://bootstrap.pypa.io/get-pip.py"
        get_pip_path = Path("get-pip.py")
        
        print(f"⏳ Скачивание get-pip.py...")
        urllib.request.urlretrieve(get_pip_url, get_pip_path)
        
        # Устанавливаем pip
        subprocess.check_call([sys.executable, str(get_pip_path)])
        
        # Удаляем временный файл
        get_pip_path.unlink()
        
        print("✅ pip успешно установлен!")
        return True
    except Exception as e:
        print(f"❌ Не удалось установить pip: {e}")
        return False


def get_installed_packages():
    """Получение списка установленных пакетов"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "list", "--format=freeze"],
            capture_output=True,
            text=True,
            check=True
        )
        installed = {}
        for line in result.stdout.strip().split('\n'):
            if '==' in line:
                package, version = line.split('==')
                installed[package.lower()] = version
        return installed
    except:
        return {}


def parse_requirements(requirements_file):
    """Парсинг requirements.txt"""
    requirements = []
    
    with open(requirements_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Пропускаем комментарии и пустые строки
            if line and not line.startswith('#'):
                requirements.append(line)
    
    return requirements


def install_dependencies(force=False, quiet=True):
    """
    Установка зависимостей из requirements.txt
    
    Args:
        force: Установить все пакеты даже если они уже установлены
        quiet: Тихая установка без вывода деталей
    """
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ Файл requirements.txt не найден!")
        return False
    
    # Проверка pip
    if not check_pip():
        if not install_pip():
            print("❌ Невозможно продолжить без pip")
            return False
    
    print("=" * 60)
    print("🔍 ПРОВЕРКА И УСТАНОВКА ЗАВИСИМОСТЕЙ")
    print("=" * 60)
    print()
    
    # Получаем установленные пакеты
    if not force:
        installed = get_installed_packages()
        print(f"📦 Найдено установленных пакетов: {len(installed)}")
    else:
        installed = {}
        print("🔄 Принудительная переустановка всех пакетов")
    
    # Парсим requirements.txt
    requirements = parse_requirements(requirements_file)
    print(f"📋 Требуется пакетов из requirements.txt: {len(requirements)}")
    print()
    
    # Определяем что нужно установить
    to_install = []
    up_to_date = []
    
    for req in requirements:
        # Получаем имя пакета без версии
        package_name = req.split('==')[0].split('>=')[0].split('<=')[0].strip()
        package_name_lower = package_name.lower().replace('_', '-').replace('.', '-')
        
        # Проверяем варианты написания имени
        variations = [
            package_name_lower,
            package_name_lower.replace('-', '_'),
            package_name_lower.replace('_', '-')
        ]
        
        is_installed = any(var in installed for var in variations)
        
        if force or not is_installed:
            to_install.append(req)
        else:
            up_to_date.append(package_name)
    
    if up_to_date and not force:
        print(f"✅ Уже установлено: {len(up_to_date)} пакетов")
        for pkg in up_to_date[:5]:  # Показываем первые 5
            print(f"   • {pkg}")
        if len(up_to_date) > 5:
            print(f"   ... и ещё {len(up_to_date) - 5}")
        print()
    
    if not to_install:
        print("🎉 Все зависимости уже установлены!")
        print()
        return True
    
    print(f"📥 Нужно установить: {len(to_install)} пакетов")
    for pkg in to_install:
        print(f"   • {pkg}")
    print()
    
    # Обновляем pip
    print("⏳ Обновление pip...")
    try:
        cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "pip"]
        if quiet:
            cmd.append("-q")
        subprocess.check_call(cmd)
        print("✅ pip обновлён")
    except subprocess.CalledProcessError:
        print("⚠️  Не удалось обновить pip, продолжаем с текущей версией")
    print()
    
    # Устанавливаем пакеты
    print("⏳ Установка пакетов...")
    print("   Это может занять несколько минут...")
    print()
    
    try:
        cmd = [
            sys.executable, "-m", "pip", "install",
            "-r", str(requirements_file)
        ]
        
        if force:
            cmd.append("--force-reinstall")
        
        if quiet:
            cmd.append("-q")
        else:
            cmd.append("--progress-bar=on")
        
        subprocess.check_call(cmd)
        
        print()
        print("=" * 60)
        print("✅ ВСЕ ЗАВИСИМОСТИ УСПЕШНО УСТАНОВЛЕНЫ!")
        print("=" * 60)
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print("=" * 60)
        print("❌ ОШИБКА ПРИ УСТАНОВКЕ ЗАВИСИМОСТЕЙ")
        print("=" * 60)
        print()
        print(f"Код ошибки: {e.returncode}")
        print()
        print("💡 Попробуйте:")
        print("   1. Установить вручную: pip install -r requirements.txt")
        print("   2. Проверить доступ к интернету")
        print("   3. Проверить права доступа (попробуйте от администратора)")
        print("   4. Обновить pip: python -m pip install --upgrade pip")
        print()
        return False


def main():
    """Основная функция"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Автоматическая установка зависимостей для бота"
    )
    parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Принудительная переустановка всех пакетов"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Подробный вывод процесса установки"
    )
    
    args = parser.parse_args()
    
    success = install_dependencies(
        force=args.force,
        quiet=not args.verbose
    )
    
    if success:
        print("🚀 Теперь можно запустить бота: python main.py")
        print()
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
