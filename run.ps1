# PowerShell скрипт для управления ботом
# Запуск: .\run.ps1 [команда]

param(
    [Parameter(Position=0)]
    [string]$Command = "start"
)

$ErrorActionPreference = "Stop"

function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

function Show-Help {
    Write-ColorOutput Green "=== Управление ботом-репетитором ==="
    Write-Output ""
    Write-Output "Использование: .\run.ps1 [команда]"
    Write-Output ""
    Write-Output "Команды:"
    Write-Output "  start          - Запустить бота"
    Write-Output "  stop           - Остановить бота (Ctrl+C)"
    Write-Output "  install        - Установить зависимости"
    Write-Output "  migrate        - Применить миграции БД"
    Write-Output "  create-migration - Создать новую миграцию"
    Write-Output "  docker-start   - Запустить через Docker"
    Write-Output "  docker-stop    - Остановить Docker контейнеры"
    Write-Output "  docker-logs    - Показать логи Docker"
    Write-Output "  test-env       - Проверить .env файл"
    Write-Output "  backup-db      - Создать бэкап базы данных"
    Write-Output "  help           - Показать эту справку"
    Write-Output ""
}

function Test-EnvFile {
    Write-ColorOutput Cyan "Проверка .env файла..."
    
    if (!(Test-Path ".env")) {
        Write-ColorOutput Red "ОШИБКА: .env файл не найден!"
        Write-Output "Скопируйте .env.example в .env и заполните его:"
        Write-Output "Copy-Item .env.example .env"
        exit 1
    }
    
    $required_vars = @("BOT_TOKEN", "ADMIN_IDS", "DB_PASSWORD", "OPENAI_API_KEY")
    $env_content = Get-Content ".env"
    
    foreach ($var in $required_vars) {
        $found = $false
        foreach ($line in $env_content) {
            if ($line -match "^$var=.+") {
                $found = $true
                break
            }
        }
        if (!$found) {
            Write-ColorOutput Red "ОШИБКА: Переменная $var не найдена или пуста в .env"
            exit 1
        }
    }
    
    Write-ColorOutput Green "✓ .env файл корректен"
}

function Install-Dependencies {
    Write-ColorOutput Cyan "Установка зависимостей..."
    
    # Проверка venv
    if (!(Test-Path "venv")) {
        Write-ColorOutput Yellow "Создание виртуального окружения..."
        python -m venv venv
    }
    
    # Активация venv
    Write-ColorOutput Yellow "Активация виртуального окружения..."
    & ".\venv\Scripts\Activate.ps1"
    
    # Установка пакетов
    Write-ColorOutput Yellow "Установка пакетов..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    Write-ColorOutput Green "✓ Зависимости установлены"
}

function Start-Bot {
    Write-ColorOutput Cyan "Запуск бота..."
    
    # Проверка .env
    Test-EnvFile
    
    # Активация venv
    if (!(Test-Path "venv\Scripts\python.exe")) {
        Write-ColorOutput Red "ОШИБКА: Виртуальное окружение не найдено!"
        Write-Output "Запустите: .\run.ps1 install"
        exit 1
    }
    
    & ".\venv\Scripts\Activate.ps1"
    
    Write-ColorOutput Green "Бот запускается..."
    Write-ColorOutput Yellow "Для остановки нажмите Ctrl+C"
    Write-Output ""
    
    python main.py
}

function Create-Migration {
    Write-ColorOutput Cyan "Создание миграции..."
    
    & ".\venv\Scripts\Activate.ps1"
    
    $message = Read-Host "Введите описание миграции"
    if ([string]::IsNullOrWhiteSpace($message)) {
        $message = "Auto migration"
    }
    
    alembic revision --autogenerate -m $message
    
    Write-ColorOutput Green "✓ Миграция создана"
}

function Apply-Migrations {
    Write-ColorOutput Cyan "Применение миграций..."
    
    & ".\venv\Scripts\Activate.ps1"
    
    alembic upgrade head
    
    Write-ColorOutput Green "✓ Миграции применены"
}

function Start-Docker {
    Write-ColorOutput Cyan "Запуск через Docker..."
    
    # Проверка .env
    Test-EnvFile
    
    # Проверка Docker
    try {
        docker --version | Out-Null
    } catch {
        Write-ColorOutput Red "ОШИБКА: Docker не установлен!"
        Write-Output "Установите Docker Desktop: https://www.docker.com/products/docker-desktop"
        exit 1
    }
    
    Write-ColorOutput Yellow "Сборка и запуск контейнеров..."
    docker-compose up --build -d
    
    Write-ColorOutput Green "✓ Контейнеры запущены"
    Write-Output ""
    Write-Output "Для просмотра логов: .\run.ps1 docker-logs"
    Write-Output "Для остановки: .\run.ps1 docker-stop"
}

function Stop-Docker {
    Write-ColorOutput Cyan "Остановка Docker контейнеров..."
    
    docker-compose down
    
    Write-ColorOutput Green "✓ Контейнеры остановлены"
}

function Show-DockerLogs {
    Write-ColorOutput Cyan "Логи Docker контейнеров..."
    Write-Output ""
    
    docker-compose logs -f bot
}

function Backup-Database {
    Write-ColorOutput Cyan "Создание бэкапа базы данных..."
    
    # Загружаем переменные из .env
    $env_vars = @{}
    Get-Content ".env" | ForEach-Object {
        if ($_ -match '^([^=]+)=(.*)$') {
            $env_vars[$matches[1]] = $matches[2]
        }
    }
    
    $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $backup_file = "backup_${timestamp}.sql"
    
    Write-ColorOutput Yellow "Создание бэкапа в $backup_file..."
    
    $env:PGPASSWORD = $env_vars['DB_PASSWORD']
    pg_dump -h $env_vars['DB_HOST'] -U $env_vars['DB_USER'] -d $env_vars['DB_NAME'] -f $backup_file
    
    if ($?) {
        Write-ColorOutput Green "✓ Бэкап создан: $backup_file"
    } else {
        Write-ColorOutput Red "ОШИБКА: Не удалось создать бэкап"
    }
}

# Обработка команд
switch ($Command.ToLower()) {
    "start" { Start-Bot }
    "install" { Install-Dependencies }
    "migrate" { Apply-Migrations }
    "create-migration" { Create-Migration }
    "docker-start" { Start-Docker }
    "docker-stop" { Stop-Docker }
    "docker-logs" { Show-DockerLogs }
    "test-env" { Test-EnvFile }
    "backup-db" { Backup-Database }
    "help" { Show-Help }
    default {
        Write-ColorOutput Red "ОШИБКА: Неизвестная команда: $Command"
        Write-Output ""
        Show-Help
        exit 1
    }
}
