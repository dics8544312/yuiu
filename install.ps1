# Скрипт установки зависимостей
Write-Host "Установка зависимостей..." -ForegroundColor Cyan

# Активируем виртуальное окружение
& ".\venv\Scripts\Activate.ps1"

# Обновляем pip
Write-Host "Обновление pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Устанавливаем зависимости по одной
Write-Host "Установка aiogram..." -ForegroundColor Yellow
pip install aiogram==3.4.1

Write-Host "Установка sqlalchemy..." -ForegroundColor Yellow
pip install sqlalchemy==2.0.25

Write-Host "Установка asyncpg..." -ForegroundColor Yellow
pip install asyncpg==0.29.0

Write-Host "Установка alembic..." -ForegroundColor Yellow
pip install alembic==1.13.1

Write-Host "Установка python-dotenv..." -ForegroundColor Yellow
pip install python-dotenv==1.0.0

Write-Host "Установка openai..." -ForegroundColor Yellow
pip install openai==1.10.0

Write-Host "Установка pydantic..." -ForegroundColor Yellow
pip install pydantic==2.5.3

Write-Host "Установка pydantic-settings..." -ForegroundColor Yellow
pip install pydantic-settings==2.1.0

Write-Host "Готово!" -ForegroundColor Green
Write-Host ""
Write-Host "Проверьте установку:" -ForegroundColor Cyan
Write-Host "python test_connection.py" -ForegroundColor White
