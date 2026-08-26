# 📦 Установка и управление зависимостями

## 🚀 Автоматическая установка

### Вариант 1: Запуск main.py (рекомендуется)

Просто запустите бота - зависимости установятся автоматически:

```bash
python main.py
```

**Что произойдет:**
1. Проверка наличия всех необходимых пакетов
2. Автоматическая установка недостающих из `requirements.txt`
3. Запуск бота

### Вариант 2: Отдельный скрипт установки

Если хотите установить зависимости отдельно:

```bash
python auto_install.py
```

**Опции:**
- `--force` или `-f` - переустановить все пакеты
- `--verbose` или `-v` - подробный вывод

**Примеры:**
```bash
# Обычная установка
python auto_install.py

# Принудительная переустановка
python auto_install.py --force

# С подробным выводом
python auto_install.py --verbose

# Комбинация
python auto_install.py -f -v
```

---

## 📋 Ручная установка

### Windows (PowerShell):

```powershell
# Создание виртуального окружения
python -m venv venv

# Активация
.\venv\Scripts\Activate.ps1

# Обновление pip
python -m pip install --upgrade pip

# Установка зависимостей
pip install -r requirements.txt
```

### Linux/Mac:

```bash
# Создание виртуального окружения
python3 -m venv venv

# Активация
source venv/bin/activate

# Обновление pip
python -m pip install --upgrade pip

# Установка зависимостей
pip install -r requirements.txt
```

---

## 🔄 Обновление зависимостей

### Обновить все пакеты до последних версий:

```bash
python update_deps.py
```

Этот скрипт:
1. Обновит pip
2. Обновит все пакеты из requirements.txt
3. Покажет отчет об обновлениях

### Обновить requirements.txt новыми версиями:

```bash
# После обновления пакетов
pip freeze > requirements.txt
```

### Обновить конкретный пакет:

```bash
pip install --upgrade имя_пакета
```

---

## ✅ Проверка установки

### Проверка окружения:

```bash
python check_env.py
```

Этот скрипт проверит:
- ✅ Версию Python
- ✅ Наличие .env файла
- ✅ Наличие всех зависимостей
- ✅ Корректность конфигурации

### Проверка конкретного пакета:

```bash
pip show имя_пакета
```

### Список установленных пакетов:

```bash
pip list
```

### Версия Python:

```bash
python --version
```

---

## 🐛 Решение проблем

### Проблема: "pip не найден"

**Windows:**
```powershell
python -m ensurepip --upgrade
```

**Linux/Mac:**
```bash
sudo apt install python3-pip  # Ubuntu/Debian
sudo yum install python3-pip  # CentOS/RHEL
brew install python3          # macOS
```

### Проблема: "Permission denied"

**Windows:** Запустите PowerShell от администратора

**Linux/Mac:**
```bash
# Используйте виртуальное окружение
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Или установите для пользователя
pip install --user -r requirements.txt
```

### Проблема: "No module named 'pip'"

```bash
python -m ensurepip --default-pip
python -m pip install --upgrade pip
```

### Проблема: Конфликты версий

```bash
# Удалите venv и создайте заново
# Windows:
Remove-Item -Recurse -Force venv
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux/Mac:
rm -rf venv
python3 -m venv venv
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```

### Проблема: "SSL Certificate Error"

```bash
# Временно отключить проверку SSL (не рекомендуется)
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### Проблема: Медленная установка

```bash
# Использовать кэш pip
pip install --cache-dir ./pip-cache -r requirements.txt

# Или использовать зеркало (например, для России)
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

---

## 📊 Список зависимостей

### Основные пакеты:

| Пакет | Версия | Назначение |
|-------|--------|------------|
| **aiogram** | 3.4.1 | Telegram Bot Framework |
| **sqlalchemy** | 2.0.25 | ORM для работы с БД |
| **asyncpg** | 0.29.0 | Драйвер PostgreSQL |
| **alembic** | 1.13.1 | Миграции БД |
| **openai** | 1.10.0 | OpenAI API клиент |
| **pydantic** | 2.5.3 | Валидация данных |
| **pydantic-settings** | 2.1.0 | Настройки приложения |
| **python-dotenv** | 1.0.0 | Загрузка .env файлов |

### Размер установки:

- **Общий размер:** ~150-200 MB
- **Время установки:** 1-3 минуты (зависит от интернета)
- **Python версия:** 3.12+ (рекомендуется)

---

## 🔐 Виртуальное окружение

### Зачем нужно?

- ✅ Изоляция зависимостей проекта
- ✅ Избежание конфликтов версий
- ✅ Простое развертывание
- ✅ Чистая система

### Создание:

```bash
python -m venv venv
```

### Активация:

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Деактивация:

```bash
deactivate
```

### Удаление:

**Windows:**
```powershell
Remove-Item -Recurse -Force venv
```

**Linux/Mac:**
```bash
rm -rf venv
```

---

## 🚀 Для хостингов

### BotHost / Railway / Heroku

Зависимости устанавливаются автоматически из `requirements.txt`.

Никаких дополнительных действий не требуется!

### VPS

При первом развертывании:

```bash
# Клонирование проекта
git clone ваш_репозиторий
cd math-tutor

# Установка
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

При обновлении:

```bash
git pull
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

### Docker

Зависимости устанавливаются внутри контейнера автоматически.

```bash
docker-compose up --build
```

---

## 💡 Советы

### 1. Используйте виртуальное окружение

Всегда создавайте venv для изоляции зависимостей.

### 2. Обновляйте pip

```bash
python -m pip install --upgrade pip
```

### 3. Проверяйте версии

```bash
python --version
pip --version
```

### 4. Кэшируйте установки

```bash
pip install --cache-dir ./pip-cache -r requirements.txt
```

### 5. Используйте auto_install.py

Для полной информации об установке.

---

## 📚 Дополнительные ресурсы

- **Python официальный сайт:** [python.org](https://python.org)
- **pip документация:** [pip.pypa.io](https://pip.pypa.io)
- **Virtual Environments:** [docs.python.org/3/tutorial/venv.html](https://docs.python.org/3/tutorial/venv.html)

---

## ✅ Чеклист после установки

- [ ] Python 3.12+ установлен
- [ ] Виртуальное окружение создано
- [ ] Виртуальное окружение активировано
- [ ] pip обновлен
- [ ] Зависимости установлены
- [ ] .env файл настроен
- [ ] База данных настроена
- [ ] Проверка `python check_env.py` пройдена
- [ ] Бот запускается `python main.py`

---

**Готово к работе!** 🎉
