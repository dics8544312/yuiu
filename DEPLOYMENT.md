# 🚀 Развертывание бота на хостинге

Это руководство покрывает развертывание бота на различных платформах хостинга.

---

## 📋 Содержание

1. [BotHost (bothost.tech / bothost.su)](#bothost)
2. [Heroku](#heroku)
3. [Railway](#railway)
4. [VPS (Ubuntu/Debian)](#vps)
5. [Docker](#docker)

---

## 🤖 BotHost (рекомендуется)

### Подготовка

1. **Создайте аккаунт** на [bothost.tech](https://bothost.tech) или [bothost.su](https://bothost.su)

2. **Загрузите проект в GitHub/GitLab**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin ваш-репозиторий
   git push -u origin main
   ```

### Настройка базы данных

**BotHost предоставляет PostgreSQL автоматически!**

1. В панели BotHost перейдите в раздел **"Database"**
2. Создайте новую базу данных PostgreSQL
3. Скопируйте данные подключения

### Настройка переменных окружения

В панели BotHost добавьте переменные окружения:

```env
# Telegram Bot
BOT_TOKEN=ваш_токен_от_botfather

# Admin IDs (через запятую)
ADMIN_IDS=123456789,987654321

# Database (из панели BotHost)
DB_HOST=db.bothost.tech
DB_PORT=5432
DB_NAME=ваша_база
DB_USER=ваш_пользователь
DB_PASSWORD=пароль_из_панели

# OpenAI
OPENAI_API_KEY=ваш_ключ_openai
OPENAI_MODEL=gpt-4o-mini

# Error Logging (опционально)
ERROR_LOG_CHANNEL_ID=-1001234567890

# Settings
DEBUG=False
```

### Развертывание

1. **Подключите репозиторий**:
   - В панели BotHost нажмите "New Bot"
   - Выберите GitHub/GitLab
   - Авторизуйте доступ к репозиторию
   - Выберите ваш репозиторий

2. **Настройте деплой**:
   - Build Command: оставьте пустым (BotHost автоматически использует requirements.txt)
   - Start Command: `python main.py`
   - Branch: `main`

3. **Инициализируйте базу данных**:
   
   Через SSH-терминал BotHost:
   ```bash
   python create_tables.py
   python add_blocked_field.py
   ```

4. **Запустите бота**:
   - Нажмите "Deploy"
   - BotHost автоматически установит зависимости и запустит бота

### Мониторинг

- **Логи**: доступны в реальном времени в панели BotHost
- **Рестарт**: автоматически при падении
- **Обновления**: push в GitHub → автоматический деплой

---

## 🟣 Heroku

### Установка Heroku CLI

```bash
# Windows (через Chocolatey)
choco install heroku-cli

# Или скачайте с heroku.com
```

### Подготовка проекта

Убедитесь что у вас есть:
- ✅ `Procfile` (уже создан)
- ✅ `requirements.txt` (есть)
- ✅ `runtime.txt` (создан)

### Создание приложения

```bash
# Вход в Heroku
heroku login

# Создание приложения
heroku create ваше-имя-бота

# Добавление PostgreSQL
heroku addons:create heroku-postgresql:mini

# Получение DATABASE_URL
heroku config:get DATABASE_URL
```

### Настройка переменных окружения

```bash
heroku config:set BOT_TOKEN=ваш_токен
heroku config:set ADMIN_IDS=123456789
heroku config:set OPENAI_API_KEY=ваш_ключ
heroku config:set OPENAI_MODEL=gpt-4o-mini
heroku config:set DEBUG=False
```

**Важно**: Heroku автоматически создаст `DATABASE_URL`. Нужно обновить `config.py` чтобы использовать её:

```python
# В config.py добавьте:
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL:
    # Heroku использует postgres://, нужно заменить на postgresql://
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
```

### Деплой

```bash
# Инициализация git (если еще не сделано)
git init
git add .
git commit -m "Deploy to Heroku"

# Добавление remote
heroku git:remote -a ваше-имя-бота

# Деплой
git push heroku main

# Запуск worker
heroku ps:scale worker=1

# Инициализация БД
heroku run python create_tables.py
heroku run python add_blocked_field.py

# Просмотр логов
heroku logs --tail
```

---

## 🚂 Railway

### Подготовка

1. Зарегистрируйтесь на [railway.app](https://railway.app)
2. Установите Railway CLI (опционально)

### Через Web интерфейс

1. **New Project** → **Deploy from GitHub repo**
2. Выберите ваш репозиторий
3. Railway автоматически обнаружит Python проект

### Настройка базы данных

1. В проекте нажмите **"New"** → **"Database"** → **"PostgreSQL"**
2. Railway создаст БД и переменные окружения автоматически

### Переменные окружения

Добавьте в Variables:

```env
BOT_TOKEN=ваш_токен
ADMIN_IDS=123456789
OPENAI_API_KEY=ваш_ключ
OPENAI_MODEL=gpt-4o-mini
DEBUG=False
```

Railway автоматически создаст переменные для PostgreSQL:
- `PGHOST`
- `PGPORT`
- `PGDATABASE`
- `PGUSER`
- `PGPASSWORD`

**Обновите config.py** чтобы использовать эти переменные:

```python
DB_HOST = os.getenv("PGHOST", "localhost")
DB_PORT = int(os.getenv("PGPORT", 5432))
DB_NAME = os.getenv("PGDATABASE", "math_tutor")
DB_USER = os.getenv("PGUSER", "postgres")
DB_PASSWORD = os.getenv("PGPASSWORD", "")
```

### Инициализация БД

В Railway CLI:
```bash
railway run python create_tables.py
railway run python add_blocked_field.py
```

### Деплой

Push в GitHub → автоматический деплой на Railway

---

## 🖥️ VPS (Ubuntu/Debian)

### Подключение к серверу

```bash
ssh root@ваш_ip_адрес
```

### Установка зависимостей

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Python 3.12
sudo apt install python3.12 python3.12-venv python3-pip -y

# PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Git
sudo apt install git -y
```

### Настройка PostgreSQL

```bash
# Вход в PostgreSQL
sudo -u postgres psql

# В консоли PostgreSQL:
CREATE DATABASE math_tutor;
CREATE USER botuser WITH PASSWORD 'сильный_пароль';
GRANT ALL PRIVILEGES ON DATABASE math_tutor TO botuser;
\q
```

### Клонирование проекта

```bash
# Создание директории
sudo mkdir -p /opt/bots
cd /opt/bots

# Клонирование
git clone ваш_репозиторий math-tutor
cd math-tutor
```

### Настройка виртуального окружения

```bash
# Создание venv
python3.12 -m venv venv

# Активация
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### Создание .env

```bash
nano .env
```

Вставьте:
```env
BOT_TOKEN=ваш_токен
ADMIN_IDS=123456789
DB_HOST=localhost
DB_PORT=5432
DB_NAME=math_tutor
DB_USER=botuser
DB_PASSWORD=сильный_пароль
OPENAI_API_KEY=ваш_ключ
OPENAI_MODEL=gpt-4o-mini
DEBUG=False
```

### Инициализация БД

```bash
python create_tables.py
python add_blocked_field.py
```

### Создание systemd сервиса

```bash
sudo nano /etc/systemd/system/math-tutor-bot.service
```

Вставьте:
```ini
[Unit]
Description=Math Tutor Telegram Bot
After=network.target postgresql.service

[Service]
Type=simple
User=root
WorkingDirectory=/opt/bots/math-tutor
Environment="PATH=/opt/bots/math-tutor/venv/bin"
ExecStart=/opt/bots/math-tutor/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Запуск сервиса

```bash
# Перезагрузка конфигурации
sudo systemctl daemon-reload

# Включение автозапуска
sudo systemctl enable math-tutor-bot

# Запуск
sudo systemctl start math-tutor-bot

# Проверка статуса
sudo systemctl status math-tutor-bot

# Просмотр логов
sudo journalctl -u math-tutor-bot -f
```

### Обновление бота

```bash
cd /opt/bots/math-tutor
git pull
sudo systemctl restart math-tutor-bot
```

---

## 🐳 Docker

### Docker Compose (локально или VPS)

Файл `docker-compose.yml` уже настроен в проекте.

### Настройка .env

Создайте `.env` как описано выше.

### Запуск

```bash
# Сборка и запуск
docker-compose up -d

# Инициализация БД (первый раз)
docker-compose exec bot python create_tables.py
docker-compose exec bot python add_blocked_field.py

# Просмотр логов
docker-compose logs -f bot

# Остановка
docker-compose down

# Обновление
docker-compose pull
docker-compose up -d --build
```

---

## 🔧 Проверка работы

После развертывания проверьте:

1. **Логи**: бот должен вывести "Бот успешно запущен!"
2. **Telegram**: отправьте `/start` боту
3. **База данных**: проверьте что таблицы созданы
4. **AI**: попробуйте задать вопрос как ученик

---

## 🐛 Решение проблем

### Бот не запускается

```bash
# Проверьте логи
# BotHost: в панели управления
# Heroku: heroku logs --tail
# Railway: в веб-интерфейсе
# VPS: sudo journalctl -u math-tutor-bot -f
```

### Ошибка подключения к БД

- Проверьте что PostgreSQL запущен
- Проверьте переменные окружения
- Проверьте что БД создана

### Ошибка OpenAI API

- Проверьте что ключ правильный
- Проверьте баланс аккаунта OpenAI
- Проверьте что модель доступна

---

## 💰 Рекомендации по стоимости

### BotHost
- **Цена**: от $3-5/месяц
- **Плюсы**: автоматический деплой, БД включена
- **Минусы**: ограничения на бесплатном плане

### Heroku
- **Цена**: от $7/месяц (Eco Dynos)
- **Плюсы**: простой деплой, масштабирование
- **Минусы**: засыпает без активности на бесплатном

### Railway
- **Цена**: от $5/месяц
- **Плюсы**: простой интерфейс, быстрый деплой
- **Минусы**: лимиты на бесплатном плане

### VPS
- **Цена**: от $4-5/месяц (Timeweb, VDSina)
- **Плюсы**: полный контроль, дешево
- **Минусы**: нужно настраивать самому

---

## ✅ Чеклист после развертывания

- [ ] Бот запустился без ошибок
- [ ] База данных инициализирована
- [ ] Создан первый код доступа
- [ ] Протестирована регистрация пользователя
- [ ] Протестирован AI репетитор
- [ ] Настроен канал для логов ошибок
- [ ] Настроен мониторинг (опционально)
- [ ] Настроен бэкап БД (опционально)

---

**Готово!** Ваш бот работает 24/7 🎉
