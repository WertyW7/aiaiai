import os
from pathlib import Path

# Базовая директория проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Директория для данных
DATA_DIR = BASE_DIR / 'data'

# Создание директории если не существует
DATA_DIR.mkdir(exist_ok=True)

# Пути к файлам данных
USERS_FILE = DATA_DIR / 'users.json'
NFT_COLLECTIONS_FILE = DATA_DIR / 'nft_collections.json'
TRANSACTIONS_FILE = DATA_DIR / 'transactions.json'
PENDING_DEPOSITS_FILE = DATA_DIR / 'pending_deposits.json'
MANAGERS_FILE = DATA_DIR / 'managers.json'
ADMINS_FILE = DATA_DIR / 'admins.json'
SETTINGS_FILE = DATA_DIR / 'settings.json'

# Настройки по умолчанию
DEFAULT_SETTINGS = {
    'card_requisites': 'Не установлены',
    'sbp_requisites': 'Не установлены',
    'crypto_wallet': 'Не установлены',
    'min_deposit': 2000,
    'language': 'ru'
}

# API для получения NFT данных
NFT_API_CONFIG = {
    'ton': {
        'enabled': True,
        'base_url': 'https://tonapi.io/v2',
        'collections': [
            'EQAOQdwdw8kGftJCSFgOErM1mBjYPe4DBPq8-AhF6vr9si5N',  # TON Diamonds
            'EQCA14o1-VWhS2efqoh_9M1b_A9DtKTuoqfmkn83AbJzwnPi',  # Fragment Numbers
        ]
    },
    'opensea': {
        'enabled': False,  # Можно включить для Ethereum NFT
        'api_key': '',
        'base_url': 'https://api.opensea.io/api/v1'
    }
}

# Валюты
CURRENCIES = {
    'RUB': 'RUB',
    'USD': 'USD',
    'EUR': 'EUR',
    'KZT': 'KZT',
    'UAH': 'UAH'
}

# Языки
LANGUAGES = {
    'ru': 'Русский',
    'en': 'English'
}