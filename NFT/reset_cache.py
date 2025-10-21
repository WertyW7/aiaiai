#!/usr/bin/env python3
"""
Скрипт для очистки кеша NFT коллекций
"""

import json
from pathlib import Path

# Путь к файлу с NFT коллекциями
NFT_FILE = Path(__file__).parent / 'data' / 'nft_collections.json'

def reset_nft_cache():
    """Очистить кеш NFT коллекций"""
    print("🔄 Очистка кеша NFT коллекций...")
    
    if NFT_FILE.exists():
        # Удаляем старый файл
        NFT_FILE.unlink()
        print(f"✅ Удален файл: {NFT_FILE}")
    
    # Создаем пустой файл
    with open(NFT_FILE, 'w', encoding='utf-8') as f:
        json.dump({}, f)
    
    print("✅ Кеш очищен!")
    print("🚀 Теперь запустите бота: python run_client.py")


if __name__ == '__main__':
    reset_nft_cache()