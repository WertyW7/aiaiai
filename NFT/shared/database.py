# shared/database.py

import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from config.settings import (
    USERS_FILE, NFT_COLLECTIONS_FILE, TRANSACTIONS_FILE,
    PENDING_DEPOSITS_FILE, MANAGERS_FILE, ADMINS_FILE, SETTINGS_FILE,
    DEFAULT_SETTINGS
)

class Database:
    """Класс для работы с JSON базой данных"""
    
    @staticmethod
    def load(file_path: Path) -> Dict:
        """Загрузка данных из JSON файла"""
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    @staticmethod
    def save(file_path: Path, data: Dict):
        """Сохранение данных в JSON файл"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def get_user(user_id: int) -> Dict:
        """Получение данных пользователя"""
        users = Database.load(USERS_FILE)
        user_id_str = str(user_id)
        
        if user_id_str not in users:
            users[user_id_str] = {
                'id': user_id_str,
                'balance': 0,
                'transactions_volume': 0,
                'nft_owned': [],
                'created_at': datetime.now().isoformat(),
                'status': 'Начальный статус аккаунта.'
            }
            Database.save(USERS_FILE, users)
        
        return users[user_id_str]
    
    @staticmethod
    def update_user(user_id: int, data: Dict):
        """Обновление данных пользователя"""
        users = Database.load(USERS_FILE)
        user_id_str = str(user_id)
        
        if user_id_str in users:
            users[user_id_str].update(data)
            Database.save(USERS_FILE, users)
    
    @staticmethod
    def get_all_users() -> Dict:
        """Получение всех пользователей"""
        return Database.load(USERS_FILE)
    
    @staticmethod
    def get_settings() -> Dict:
        """Получение настроек системы"""
        settings = Database.load(SETTINGS_FILE)
        if not settings:
            settings = DEFAULT_SETTINGS.copy()
            Database.save(SETTINGS_FILE, settings)
        return settings
    
    @staticmethod
    def update_settings(data: Dict):
        """Обновление настроек системы"""
        settings = Database.get_settings()
        settings.update(data)
        Database.save(SETTINGS_FILE, settings)
    
    @staticmethod
    def get_nft_collections() -> Dict:
        """Получение NFT коллекций"""
        return Database.load(NFT_COLLECTIONS_FILE)
    
    @staticmethod
    def save_nft_collections(collections: Dict):
        """Сохранение NFT коллекций"""
        Database.save(NFT_COLLECTIONS_FILE, collections)
    
    @staticmethod
    def get_transactions(user_id: int) -> list:
        """Получение транзакций пользователя"""
        transactions = Database.load(TRANSACTIONS_FILE)
        return transactions.get(str(user_id), [])
    
    @staticmethod
    def add_transaction(user_id: int, transaction: Dict):
        """Добавление транзакции"""
        transactions = Database.load(TRANSACTIONS_FILE)
        user_id_str = str(user_id)
        
        if user_id_str not in transactions:
            transactions[user_id_str] = []
        
        transaction['date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        transactions[user_id_str].append(transaction)
        Database.save(TRANSACTIONS_FILE, transactions)
    
    @staticmethod
    def get_pending_deposits() -> Dict:
        """Получение ожидающих заявок на пополнение"""
        return Database.load(PENDING_DEPOSITS_FILE)
    
    @staticmethod
    def add_pending_deposit(deposit: Dict) -> str:
        """Добавление заявки на пополнение"""
        deposits = Database.get_pending_deposits()
        deposit_id = f"DEP_{deposit['user_id']}_{int(datetime.now().timestamp())}"
        deposit['id'] = deposit_id
        deposit['created_at'] = datetime.now().isoformat()
        deposits[deposit_id] = deposit
        Database.save(PENDING_DEPOSITS_FILE, deposits)
        return deposit_id
    
    @staticmethod
    def remove_pending_deposit(deposit_id: str):
        """Удаление заявки на пополнение"""
        deposits = Database.get_pending_deposits()
        if deposit_id in deposits:
            del deposits[deposit_id]
            Database.save(PENDING_DEPOSITS_FILE, deposits)
    
    @staticmethod
    def get_managers() -> Dict:
        """Получение списка менеджеров"""
        return Database.load(MANAGERS_FILE)
    
    @staticmethod
    def get_admins() -> Dict:
        """Получение списка администраторов"""
        return Database.load(ADMINS_FILE)
    
    @staticmethod
    def is_admin(user_id: int) -> bool:
        """Проверка, является ли пользователь администратором"""
        admins = Database.get_admins()
        return str(user_id) in admins
    
    @staticmethod
    def is_manager(user_id: int) -> bool:
        """Проверка, является ли пользователь менеджером"""
        managers = Database.get_managers()
        return str(user_id) in managers or Database.is_admin(user_id)
    
    @staticmethod
    def add_manager(user_id: int, added_by: int):
        """Добавление менеджера"""
        managers = Database.get_managers()
        managers[str(user_id)] = {
            'id': str(user_id),
            'added_by': str(added_by),
            'added_at': datetime.now().isoformat()
        }
        Database.save(MANAGERS_FILE, managers)
    
    @staticmethod
    def remove_manager(user_id: int):
        """Удаление менеджера"""
        managers = Database.get_managers()
        user_id_str = str(user_id)
        if user_id_str in managers:
            del managers[user_id_str]
            Database.save(MANAGERS_FILE, managers)