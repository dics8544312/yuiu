#!/usr/bin/env python3
"""
Обёртка для запуска на BotHost
"""
import sys
import os

# Добавляем /app в путь
sys.path.insert(0, '/app')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Запускаем main
if __name__ == "__main__":
    import main
