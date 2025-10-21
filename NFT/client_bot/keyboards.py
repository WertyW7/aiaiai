# client_bot/keyboards.py - ОБНОВЛЕННАЯ ВЕРСИЯ С ЛОКАЛИЗАЦИЕЙ

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from shared.localization import Localization

class ClientKeyboards:
    """Класс для создания клавиатур клиентского бота"""
    
    @staticmethod
    def main_menu(lang='ru'):
        """Главное меню - 2x2 + 1"""
        loc = Localization()
        keyboard = [
            [
                InlineKeyboardButton(loc.get('cabinet', lang), callback_data="cabinet"),
                InlineKeyboardButton(loc.get('settings', lang), callback_data="settings")
            ],
            [
                InlineKeyboardButton(loc.get('exchange', lang), callback_data="exchange"),
                InlineKeyboardButton(loc.get('nft_market', lang), callback_data="nft_market")
            ],
            [InlineKeyboardButton(loc.get('info', lang), callback_data="info")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def cabinet(lang='ru'):
        """Меню личного кабинета"""
        loc = Localization()
        keyboard = [
            [
                InlineKeyboardButton(loc.get('deposit', lang), callback_data="deposit"),
                InlineKeyboardButton(loc.get('withdraw', lang), callback_data="withdraw")
            ],
            [InlineKeyboardButton(loc.get('transaction_history', lang), switch_inline_query_current_chat="account_transactions")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="main")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def deposit_methods(lang='ru'):
        """Методы пополнения"""
        loc = Localization()
        keyboard = [
            [InlineKeyboardButton(loc.get('deposit_card', lang), callback_data="deposit_card")],
            [InlineKeyboardButton(loc.get('deposit_crypto', lang), callback_data="deposit_crypto")],
            [InlineKeyboardButton(loc.get('deposit_promo', lang), callback_data="deposit_promo")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="cabinet")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def crypto_list(lang='ru'):
        """Список криптовалют для пополнения"""
        loc = Localization()
        keyboard = [
            [InlineKeyboardButton("Tether (USDT)", callback_data="crypto_usdt")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="deposit")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def withdraw_methods(lang='ru'):
        """Методы вывода"""
        loc = Localization()
        keyboard = [
            [InlineKeyboardButton(loc.get('withdraw_card', lang), callback_data="withdraw_card")],
            [InlineKeyboardButton(loc.get('withdraw_sbp', lang), callback_data="withdraw_sbp")],
            [InlineKeyboardButton(loc.get('withdraw_crypto', lang), callback_data="withdraw_crypto")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="cabinet")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def back_to(callback_data, lang='ru'):
        """Кнопка Назад"""
        loc = Localization()
        keyboard = [[InlineKeyboardButton(loc.get('back', lang), callback_data=callback_data)]]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def exchange(lang='ru'):
        """Меню биржи"""
        loc = Localization()
        keyboard = [
            [InlineKeyboardButton(loc.get('select_crypto', lang), switch_inline_query_current_chat="crypto")],
            [InlineKeyboardButton(loc.get('transaction_history', lang), switch_inline_query_current_chat="account_transactions")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="main")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def nft_market(lang='ru'):
        """Меню NFT маркета"""
        loc = Localization()
        keyboard = [
            [InlineKeyboardButton(loc.get('nft_collections', lang), switch_inline_query_current_chat="NFT_collection?search=")],
            [InlineKeyboardButton(loc.get('purchased_nft', lang), switch_inline_query_current_chat="purchased_NFT?mirror_id=1")],
            [InlineKeyboardButton(loc.get('personal_nft', lang), switch_inline_query_current_chat="NFT_personal_collections")],
            [InlineKeyboardButton(loc.get('blockchain_ops', lang), switch_inline_query_current_chat="NFT_transactions")],
            [InlineKeyboardButton(loc.get('favorite_nft', lang), switch_inline_query_current_chat="saved_NFT_token?search=")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="main")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def settings(lang='ru', currency='RUB'):
        """Меню настроек"""
        loc = Localization()
        flag = loc.get_lang_flag(lang)
        keyboard = [
            [InlineKeyboardButton(f"{flag} {loc.get('language_bot', lang)}", callback_data="settings_lang")],
            [InlineKeyboardButton(f"🏦 {loc.get('currency', lang)} — {currency}", callback_data="settings_currency")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="main")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def info(lang='ru'):
        """Меню информации"""
        loc = Localization()
        keyboard = [
            [InlineKeyboardButton(loc.get('support', lang), url="https://t.me/support")],
            [InlineKeyboardButton(loc.get('user_agreement', lang), callback_data="agreement")],
            [InlineKeyboardButton(loc.get('latest_news', lang), callback_data="news")],
            [InlineKeyboardButton(loc.get('back', lang), callback_data="main")]
        ]
        return InlineKeyboardMarkup(keyboard)