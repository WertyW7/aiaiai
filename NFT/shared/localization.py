# shared/localization.py - Локализация для русского и английского

class Localization:
    """Класс для локализации текстов"""
    
    TEXTS = {
        'ru': {
            # Главное меню
            'main_menu': '',
            
            # Кнопки
            'cabinet': 'Кабинет',
            'settings': 'Настройки',
            'exchange': 'Биржа',
            'nft_market': 'NFT маркет',
            'info': 'Информация',
            'back': '‹ Назад',
            
            # Кабинет
            'cabinet_title': 'ЛИЧНЫЙ КАБИНЕТ',
            'user_id': 'Идентификатор',
            'spot_account': 'Спотовый счёт',
            'transaction_volume': 'Оборот транзакций',
            'deposit': '📥 Пополнить',
            'withdraw': '📤 Вывести',
            'transaction_history': 'История транзакций',
            
            # Биржа
            'exchange_desc': '''Здесь вы можете торговать криптовалютой так же удобно, как на обычной бирже.

Все ордера обрабатываются автоматически, обеспечивая быстрое и эффективное исполнение сделок.''',
            'select_crypto': 'Выбрать криптовалюту',
            
            # NFT
            'nft_market_desc': '''Здесь вы можете торговать NFT-токенами, как на обычной торговой платформе.

Все сделки обрабатываются практически мгновенно.''',
            'nft_collections': 'Выбрать коллекцию NFT',
            'purchased_nft': 'Приобретённые NFT-токены',
            'personal_nft': 'Персональные NFT-коллекции',
            'blockchain_ops': 'Мои операции на блокчейне',
            'favorite_nft': 'Избранные NFT-токены',
            
            # Пополнение/Вывод
            'deposit_methods': 'Для пополнения баланса, выберите один из доступных методов:',
            'withdraw_methods': 'Для вывода средств, выберите один из доступных методов:',
            'deposit_card': 'Пополнение картой',
            'deposit_crypto': 'Криптовалюта',
            'deposit_promo': 'Ввести промокод',
            'withdraw_card': 'Перевод на карту',
            'withdraw_sbp': 'Перевод через СБП',
            'withdraw_crypto': 'Криптокошелёк',
            
            # Настройки
            'settings_desc': '⚙️ Здесь вы можете настроить взаимодействие с ботом.',
            'current_lang': 'Текущий язык',
            'current_currency': 'Текущая валюта',
            'language_bot': 'Язык бота',
            'currency': 'Валюта',
            'select_language': 'Выберите язык бота.',
            'select_currency': 'Выберите валюту бота.',
            
            # Информация
            'support': 'Обратиться в поддержку',
            'user_agreement': 'Пользовательские соглашения',
            'latest_news': 'Последние новости',
            
            # Пустые результаты
            'no_transactions': 'Финансовые операции отсутствуют.',
            'no_nft_ops': 'У вас еще нет ни одной операции!',
            'no_saved_nft': 'Добавьте понравившийся NFT-токен в избранное!',
            'no_purchased_nft': 'Не найдено\n\nЗдесь будет список ваших NFT-токенов!',
            'no_personal_collections': 'Создать персональную NFT-коллекцию',
            
            # Статусы
            'initial_status': 'Начальный статус аккаунта.',
        },
        
        'en': {
            # Main menu
            'main_menu': '',
            
            # Buttons
            'cabinet': 'Cabinet',
            'settings': 'Settings',
            'exchange': 'Exchange',
            'nft_market': 'NFT Market',
            'info': 'Information',
            'back': '‹ Back',
            
            # Cabinet
            'cabinet_title': 'PERSONAL CABINET',
            'user_id': 'ID',
            'spot_account': 'Spot Account',
            'transaction_volume': 'Transaction Volume',
            'deposit': '📥 Deposit',
            'withdraw': '📤 Withdraw',
            'transaction_history': 'Transaction History',
            
            # Exchange
            'exchange_desc': '''Here you can trade cryptocurrency as conveniently as on a regular exchange.

All orders are processed automatically, ensuring fast and efficient execution of trades.''',
            'select_crypto': 'Select Cryptocurrency',
            
            # NFT
            'nft_market_desc': '''Here you can trade NFT tokens just like on a regular trading platform.

All transactions are processed almost instantly.''',
            'nft_collections': 'Select NFT Collection',
            'purchased_nft': 'Purchased NFT Tokens',
            'personal_nft': 'Personal NFT Collections',
            'blockchain_ops': 'My Blockchain Operations',
            'favorite_nft': 'Favorite NFT Tokens',
            
            # Deposit/Withdraw
            'deposit_methods': 'To top up your balance, choose one of the available methods:',
            'withdraw_methods': 'To withdraw funds, choose one of the available methods:',
            'deposit_card': 'Card Deposit',
            'deposit_crypto': 'Cryptocurrency',
            'deposit_promo': 'Enter Promo Code',
            'withdraw_card': 'Card Transfer',
            'withdraw_sbp': 'SBP Transfer',
            'withdraw_crypto': 'Crypto Wallet',
            
            # Settings
            'settings_desc': '⚙️ Here you can customize your interaction with the bot.',
            'current_lang': 'Current Language',
            'current_currency': 'Current Currency',
            'language_bot': 'Bot Language',
            'currency': 'Currency',
            'select_language': 'Select bot language.',
            'select_currency': 'Select bot currency.',
            
            # Information
            'support': 'Contact Support',
            'user_agreement': 'User Agreement',
            'latest_news': 'Latest News',
            
            # Empty results
            'no_transactions': 'No financial transactions.',
            'no_nft_ops': 'You have no operations yet!',
            'no_saved_nft': 'Add your favorite NFT token to favorites!',
            'no_purchased_nft': 'Not found\n\nHere will be a list of your NFT tokens!',
            'no_personal_collections': 'Create Personal NFT Collection',
            
            # Statuses
            'initial_status': 'Initial account status.',
        }
    }
    
    @classmethod
    def get(cls, key: str, lang: str = 'ru') -> str:
        """Получить локализованный текст"""
        return cls.TEXTS.get(lang, {}).get(key, cls.TEXTS['ru'].get(key, key))
    
    @classmethod
    def get_lang_flag(cls, lang: str) -> str:
        """Получить флаг языка"""
        flags = {
            'ru': '🇷🇺',
            'en': '🇬🇧'
        }
        return flags.get(lang, '🇷🇺')
    
    @classmethod
    def get_lang_name(cls, lang: str, in_lang: str = None) -> str:
        """Получить название языка"""
        if in_lang is None:
            in_lang = lang
        
        names = {
            'ru': {'ru': 'Русский', 'en': 'Russian'},
            'en': {'ru': 'Английский', 'en': 'English'}
        }
        return names.get(lang, {}).get(in_lang, 'Unknown')


# Пример использования
if __name__ == "__main__":
    loc = Localization()
    
    print("Русский:")
    print(f"  Кабинет: {loc.get('cabinet', 'ru')}")
    print(f"  Биржа: {loc.get('exchange', 'ru')}")
    print(f"  Флаг: {loc.get_lang_flag('ru')}")
    print()
    
    print("English:")
    print(f"  Cabinet: {loc.get('cabinet', 'en')}")
    print(f"  Exchange: {loc.get('exchange', 'en')}")
    print(f"  Flag: {loc.get_lang_flag('en')}")