#!/usr/bin/env python3
"""
Скрипт запуска панели менеджера
"""

import sys
from pathlib import Path

# Добавляем корневую директорию в путь
sys.path.insert(0, str(Path(__file__).parent))

from manager_bot.main import main

if __name__ == '__main__':
    print("Запуск панели менеджера...")
    main()