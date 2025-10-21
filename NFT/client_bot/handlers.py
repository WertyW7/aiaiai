# client_bot/handlers.py - ПОЛНЫЙ КОД

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import ContextTypes
from client_bot.messages import ClientMessages, ButtonTexts
from client_bot.keyboards import ClientKeyboards
from shared.database import Database
from shared.nft_api import NFTAPIIntegration
from shared.crypto_api import CryptoAPIIntegration
import logging

logger = logging.getLogger(__name__)

IMAGES = {
    'main': 'https://i.postimg.cc/dV0JJpMh/photo-2025-02-24-19-21-13.jpg',
    'cabinet': 'https://i.postimg.cc/2S5CCMp8/photo-2024-08-07-14-17-41.jpg',
    'deposit': 'https://i.postimg.cc/NfDgqYnL/photo-2024-08-07-14-15-45.jpg',
    'deposit_card': 'https://i.postimg.cc/28GzRmty/photo-2024-08-07-14-16-32.jpg',
    'deposit_crypto': 'https://i.postimg.cc/28GzRmty/photo-2024-08-07-14-16-32.jpg',
    'deposit_promo': 'https://i.postimg.cc/T3PTTF8L/photo-2024-08-07-14-15-11.jpg',
    'withdraw': 'https://i.postimg.cc/8P41QDY5/photo-2024-08-07-14-15-27.jpg',
    'withdraw_card': 'https://i.postimg.cc/wMV3GNJj/photo-2024-08-07-14-16-323.jpg',
    'withdraw_sbp': 'https://i.postimg.cc/wMV3GNJj/photo-2024-08-07-14-16-323.jpg',
    'withdraw_crypto': 'https://i.postimg.cc/wMV3GNJj/photo-2024-08-07-14-16-323.jpg',
    'exchange': 'https://i.postimg.cc/T3PTTF8P/photo-2024-08-07-14-17-54.jpg',
    'nft_market': 'https://i.postimg.cc/K8YmmwX3/photo-2025-02-24-19-22-10.jpg',
    'settings': 'https://i.postimg.cc/zX7JZ5QL/photo-2024-08-07-14-17-04.jpg',
    'info': 'https://i.postimg.cc/zX7JZ5Qy/photo-2024-08-07-14-16-37.jpg',
}

class ClientHandlers:
    def __init__(self):
        self.messages = ClientMessages()
        self.keyboards = ClientKeyboards()
        self.db = Database()
        self.nft_api = NFTAPIIntegration()
        self.crypto_api = CryptoAPIIntegration()
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        self.db.get_user(user.id)
        text = self.messages.MAIN_MENU
        
        if update.message:
            try:
                message = await update.message.reply_photo(photo=IMAGES['main'], caption=text, reply_markup=self.keyboards.main_menu())
                context.user_data['menu_message_id'] = message.message_id
            except:
                message = await update.message.reply_text(text, reply_markup=self.keyboards.main_menu())
                context.user_data['menu_message_id'] = message.message_id
        else:
            await update.callback_query.edit_message_text(text, reply_markup=self.keyboards.main_menu())
    
    async def _show_with_image(self, query, text: str, keyboard, image_key: str):
        try:
            await query.edit_message_media(media=InputMediaPhoto(media=IMAGES.get(image_key, IMAGES['main']), caption=text), reply_markup=keyboard)
        except:
            try:
                await query.edit_message_text(text, reply_markup=keyboard)
            except:
                pass
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        user = self.db.get_user(query.from_user.id)
        data = query.data
        
        if data == "main": await self._show_main_menu(query)
        elif data == "cabinet": await self._show_cabinet(query, user)
        elif data == "deposit": await self._show_deposit_methods(query)
        elif data == "deposit_card": await self._show_deposit_card(query); context.user_data['awaiting'] = 'deposit_amount'
        elif data == "deposit_crypto": await self._show_deposit_crypto(query)
        elif data == "crypto_usdt": await self._show_crypto_wallet(query, "USDT")
        elif data == "deposit_promo": await self._show_deposit_promo(query); context.user_data['awaiting'] = 'promo_code'
        elif data == "withdraw": await self._show_withdraw_methods(query)
        elif data == "withdraw_card": await self._show_withdraw_card(query); context.user_data['awaiting'] = 'withdraw_card_details'
        elif data == "withdraw_sbp": await self._show_withdraw_sbp(query); context.user_data['awaiting'] = 'withdraw_sbp_details'
        elif data == "withdraw_crypto": await self._show_withdraw_crypto(query); context.user_data['awaiting'] = 'withdraw_crypto_details'
        elif data == "transactions": await self._show_transactions(query, user)
        elif data == "exchange": await self._show_exchange(query)
        elif data == "crypto_txs": await self._show_crypto_transactions(query, user)
        elif data == "nft_market": await self._show_nft_market(query)
        elif data == "purchased_nft": await self._show_purchased_nft(query, user)
        elif data == "personal_nft": await self._show_personal_nft(query)
        elif data == "blockchain_ops": await self._show_blockchain_ops(query, user)
        elif data == "favorite_nft": await self._show_favorite_nft(query, user)
        elif data == "settings": await self._show_settings(query)
        elif data == "settings_lang": await self._show_language_select(query)
        elif data.startswith("lang_"): await self._set_language(query, user, data.replace("lang_", ""))
        elif data == "settings_currency": await self._show_currency_select(query)
        elif data.startswith("curr_"): await self._set_currency(query, user, data.replace("curr_", ""))
        elif data == "info": await self._show_info(query)
        elif data == "agreement": await self._show_agreement(query)
        elif data == "news": await self._show_news(query)
        elif data.startswith("buy_"): await self._show_buy_crypto(query, data.replace("buy_", ""))
        elif data.startswith("sell_"): await self._show_sell_crypto(query, data.replace("sell_", ""))
        elif data.startswith("swap_"): await self._show_swap_crypto(query, data.replace("swap_", ""))
        elif data.startswith("open_deal_"): await self._show_open_deal(query, data.replace("open_deal_", ""))
    
    async def message_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        awaiting = context.user_data.get('awaiting')
        
        if text.startswith('crypto_selected_'):
            try: await update.message.delete()
            except: pass
            await self._send_crypto_details_with_buttons(update, context, text.replace('crypto_selected_', ''))
            return
        
        if text.startswith('nft_collection_selected_'):
            try: await update.message.delete()
            except: pass
            await self._send_nft_collection_details(update, context, text.replace('nft_collection_selected_', ''))
            return
        
        if awaiting == 'deposit_amount': await self._process_deposit_amount(update, context, text)
        elif awaiting == 'promo_code': await self._process_promo_code(update, context, text)
        elif awaiting == 'withdraw_card_details': await self._process_withdraw_card(update, context, text)
        elif awaiting == 'withdraw_sbp_details': await self._process_withdraw_sbp(update, context, text)
        elif awaiting == 'withdraw_crypto_details': await self._process_withdraw_crypto(update, context, text)
    
    async def _send_crypto_details_with_buttons(self, update, context, crypto_symbol):
        try:
            prices = await self.crypto_api.get_crypto_prices()
            if crypto_symbol in prices:
                crypto_data = prices[crypto_symbol]
                text = f"Здесь вы можете быстро приобрести, продать, обменять {crypto_symbol} по рыночной цене.\n\nПолное название: {crypto_data['name']}\nКурс в вашей валюте: {self.crypto_api.format_price(crypto_data['price_rub'])}₽"
                keyboard = [[InlineKeyboardButton("📈 Купить", callback_data=f"buy_{crypto_symbol}"), InlineKeyboardButton("📉 Продать", callback_data=f"sell_{crypto_symbol}")], [InlineKeyboardButton("🔄 Обменять криптовалюту", callback_data=f"swap_{crypto_symbol}")], [InlineKeyboardButton("💼 Открыть сделку", callback_data=f"open_deal_{crypto_symbol}")], [InlineKeyboardButton("< Назад", callback_data="exchange")]]
                await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
        except: await update.message.reply_text("Ошибка загрузки данных.")
    
    async def _send_nft_collection_details(self, update, context, collection_id):
        try:
            collections = self.db.get_nft_collections()
            collection = collections.get(collection_id)
            if collection:
                text = f"📦 {collection['name']}\n\nОбъём: {collection['volume']:.4f} {collection['currency']}\nМинимум: {collection['min_price']:.4f} {collection['currency']}\nКоличество: {collection['count']} NFT"
                keyboard = [[InlineKeyboardButton("< Назад", callback_data="nft_market")]]
                if collection.get('image'):
                    try: await update.message.reply_photo(photo=collection['image'], caption=text, reply_markup=InlineKeyboardMarkup(keyboard))
                    except: await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
                else: await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
        except: await update.message.reply_text("Ошибка загрузки коллекции.")
    
    async def _show_main_menu(self, query): await self._show_with_image(query, self.messages.MAIN_MENU, self.keyboards.main_menu(), 'main')
    async def _show_cabinet(self, query, user): await self._show_with_image(query, self.messages.CABINET.format(user_id=user['id'], balance=user.get('balance', 0), volume=user.get('transactions_volume', 0), status=user.get('status', 'Начальный статус аккаунта.')), self.keyboards.cabinet(), 'cabinet')
    async def _show_deposit_methods(self, query): await self._show_with_image(query, self.messages.DEPOSIT_METHODS, self.keyboards.deposit_methods(), 'deposit')
    async def _show_deposit_card(self, query): await self._show_with_image(query, self.messages.DEPOSIT_CARD.format(min_amount=self.db.get_settings().get('min_deposit', 2000)), self.keyboards.back_to("deposit"), 'deposit_card')
    async def _show_deposit_crypto(self, query): await self._show_with_image(query, self.messages.DEPOSIT_CRYPTO_SELECT, self.keyboards.crypto_list(), 'deposit_crypto')
    async def _show_deposit_promo(self, query): await self._show_with_image(query, "Введите промокод:", self.keyboards.back_to("deposit"), 'deposit_promo')
    async def _show_withdraw_methods(self, query): await self._show_with_image(query, self.messages.WITHDRAW_METHODS, self.keyboards.withdraw_methods(), 'withdraw')
    async def _show_withdraw_card(self, query): await self._show_with_image(query, "Введите номер карты и сумму вывода:", self.keyboards.back_to("withdraw"), 'withdraw_card')
    async def _show_withdraw_sbp(self, query): await self._show_with_image(query, "Введите номер телефона и сумму вывода:", self.keyboards.back_to("withdraw"), 'withdraw_sbp')
    async def _show_withdraw_crypto(self, query): await self._show_with_image(query, "Введите адрес кошелька и сумму вывода:", self.keyboards.back_to("withdraw"), 'withdraw_crypto')
    async def _show_exchange(self, query): await self._show_with_image(query, self.messages.EXCHANGE, self.keyboards.exchange(), 'exchange')
    async def _show_nft_market(self, query): await self._show_with_image(query, self.messages.NFT_MARKET, self.keyboards.nft_market(), 'nft_market')
    async def _show_settings(self, query): await self._show_with_image(query, f"{self.messages.SETTINGS}\n\nТекущий язык: 🇷🇺 Русский\nТекущая валюта: RUB", self.keyboards.settings(), 'settings')
    async def _show_info(self, query): await self._show_with_image(query, self.messages.get_info_text(), self.keyboards.info(), 'info')
    
    async def _show_crypto_wallet(self, query, crypto): await query.edit_message_text(f"Кошелек {crypto} (TRC-20):\n{self.db.get_settings().get('crypto_wallet', 'Не установлен')}\n\nПосле отправки средств, они автоматически зачислятся на ваш баланс.", reply_markup=self.keyboards.back_to("deposit_crypto"))
    async def _show_transactions(self, query, user): await query.edit_message_text(self.messages.NO_TRANSACTIONS if not self.db.get_transactions(int(user['id'])) else "История транзакций:\n\n" + "\n".join([f"{tx.get('type', 'Операция')}: {tx.get('amount', 0)}₽ - {tx.get('date', '')}" for tx in self.db.get_transactions(int(user['id']))[-10:]]), reply_markup=self.keyboards.back_to("cabinet"))
    async def _show_crypto_transactions(self, query, user): await query.edit_message_text(self.messages.NO_CRYPTO_TRANSACTIONS, reply_markup=self.keyboards.back_to("exchange"))
    async def _show_purchased_nft(self, query, user): await query.edit_message_text(self.messages.NO_PURCHASED_NFT, reply_markup=self.keyboards.back_to("nft_market"))
    async def _show_personal_nft(self, query): await query.edit_message_text(self.messages.NO_PERSONAL_COLLECTIONS, reply_markup=self.keyboards.back_to("nft_market"))
    async def _show_blockchain_ops(self, query, user): await query.edit_message_text(self.messages.NO_BLOCKCHAIN_OPS, reply_markup=self.keyboards.back_to("nft_market"))
    async def _show_favorite_nft(self, query, user): await query.edit_message_text(self.messages.NO_SAVED_NFT, reply_markup=self.keyboards.back_to("nft_market"))
    async def _show_language_select(self, query): await query.edit_message_text(self.messages.LANGUAGE_SELECT, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ 🇷🇺 Русский", callback_data="lang_ru")], [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")], [InlineKeyboardButton(f"< {ButtonTexts.BACK}", callback_data="settings")]]))
    async def _set_language(self, query, user, lang): self.db.update_user(int(user['id']), {'language': lang}); await query.answer(f"Язык изменен на {'Русский' if lang == 'ru' else 'English'}", show_alert=True); await self._show_settings(query)
    async def _show_currency_select(self, query): await query.edit_message_text(self.messages.CURRENCY_SELECT, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(f"✅ {curr}" if curr == 'RUB' else curr, callback_data=f"curr_{curr.lower()}")] for curr in ['RUB', 'UAH', 'KZT', 'USD', 'EUR']] + [[InlineKeyboardButton(f"< {ButtonTexts.BACK}", callback_data="settings")]]))
    async def _set_currency(self, query, user, currency): self.db.update_user(int(user['id']), {'currency': currency.upper()}); await query.answer(f"Валюта изменена на {currency.upper()}", show_alert=True); await self._show_settings(query)
    async def _show_agreement(self, query): await query.edit_message_text("Пользовательское соглашение...", reply_markup=self.keyboards.back_to("info"))
    async def _show_news(self, query): await query.edit_message_text("Последние новости...", reply_markup=self.keyboards.back_to("info"))
    async def _show_buy_crypto(self, query, crypto): await query.edit_message_text(f"Введите сумму в рублях для покупки {crypto}:", reply_markup=self.keyboards.back_to("exchange"))
    async def _show_sell_crypto(self, query, crypto): await query.edit_message_text(f"Введите количество {crypto} для продажи:", reply_markup=self.keyboards.back_to("exchange"))
    async def _show_swap_crypto(self, query, crypto): await query.edit_message_text(f"Обмен {crypto}.\n\nВыберите на какую криптовалюту обменять:", reply_markup=self.keyboards.back_to("exchange"))
    async def _show_open_deal(self, query, crypto): await query.edit_message_text(f"Открыть сделку с {crypto}.\n\nВведите параметры сделки:", reply_markup=self.keyboards.back_to("exchange"))
    
    async def _process_deposit_amount(self, update, context, text):
        try:
            amount = float(text)
            if amount < self.db.get_settings().get('min_deposit', 2000): await update.message.reply_text(f"Минимальная сумма: {self.db.get_settings().get('min_deposit', 2000)}₽"); return
            context.user_data['deposit_amount'] = amount; context.user_data['awaiting'] = 'deposit_proof'
            await update.message.reply_text(f"Переведите {amount}₽ на карту:\n{self.db.get_settings().get('card_requisites', 'Не установлены')}\n\nПосле перевода отправьте скриншот чека.")
        except: await update.message.reply_text("Введите корректную сумму.")
    
    async def _process_promo_code(self, update, context, text): await update.message.reply_text("Промокод не найден."); context.user_data.clear()
    async def _process_withdraw_card(self, update, context, text): await update.message.reply_text("Заявка на вывод отправлена."); context.user_data.clear()
    async def _process_withdraw_sbp(self, update, context, text): await update.message.reply_text("Заявка на вывод отправлена."); context.user_data.clear()
    async def _process_withdraw_crypto(self, update, context, text): await update.message.reply_text("Заявка на вывод отправлена."); context.user_data.clear()
    
    async def photo_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if context.user_data.get('awaiting') == 'deposit_proof':
            deposit = {'user_id': str(update.effective_user.id), 'amount': context.user_data.get('deposit_amount', 0), 'method': 'card', 'photo_id': update.message.photo[-1].file_id}
            self.db.add_pending_deposit(deposit)
            await update.message.reply_text("Заявка на пополнение отправлена!\n\nОжидайте подтверждения от менеджера.")
            context.user_data.clear()