# client_bot/handlers/exchange.py

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from .base import BaseHandler
import logging

logger = logging.getLogger(__name__)


class ExchangeHandler(BaseHandler):
    """Обработчики биржи и криптовалют"""
    
    async def _show_exchange(self, query):
        """Показать биржу"""
        text = self.messages.EXCHANGE
        await self._show_with_image(query, text, self.keyboards.exchange(), 'exchange')
    
    async def _show_crypto_transactions(self, query, user):
        """Показать транзакции с криптовалютой"""
        text = self.messages.NO_CRYPTO_TRANSACTIONS
        await query.edit_message_text(text, reply_markup=self.keyboards.back_to("exchange"))
    
    async def _send_crypto_details_with_buttons(self, update: Update, context: ContextTypes.DEFAULT_TYPE, crypto_symbol: str):
        """Отправить детали криптовалюты с кнопками действий"""
        try:
            prices = await self.crypto_api.get_crypto_prices()
            
            if crypto_symbol in prices:
                crypto_data = prices[crypto_symbol]
                price_rub = self.crypto_api.format_price(crypto_data['price_rub'])
                
                text = f"""Здесь вы можете быстро приобрести, продать, обменять {crypto_symbol} по рыночной цене.

Полное название: {crypto_data['name']}
Курс в вашей валюте: {price_rub}₽"""
                
                keyboard = [
                    [
                        InlineKeyboardButton("📈 Купить", callback_data=f"buy_{crypto_symbol}"),
                        InlineKeyboardButton("📉 Продать", callback_data=f"sell_{crypto_symbol}")
                    ],
                    [InlineKeyboardButton("🔄 Обменять криптовалюту", callback_data=f"swap_{crypto_symbol}")],
                    [InlineKeyboardButton("💼 Открыть сделку", callback_data=f"open_deal_{crypto_symbol}")],
                    [InlineKeyboardButton(f"< Назад", callback_data="exchange")]
                ]
                
                await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
            else:
                await update.message.reply_text("Криптовалюта не найдена.")
        
        except Exception as e:
            logger.error(f"Ошибка показа деталей крипты: {e}")
            await update.message.reply_text("Ошибка загрузки данных.")
    
    async def _show_buy_crypto(self, query, crypto):
        """Показать форму покупки криптовалюты"""
        text = f"Введите сумму в рублях для покупки {crypto}:"
        await query.edit_message_text(text, reply_markup=self.keyboards.back_to("exchange"))
    
    async def _show_sell_crypto(self, query, crypto):
        """Показать форму продажи криптовалюты"""
        text = f"Введите количество {crypto} для продажи:"
        await query.edit_message_text(text, reply_markup=self.keyboards.back_to("exchange"))
    
    async def _show_swap_crypto(self, query, crypto):
        """Показать форму обмена криптовалюты"""
        text = f"Обмен {crypto}.\n\nВыберите на какую криптовалюту обменять:"
        await query.edit_message_text(text, reply_markup=self.keyboards.back_to("exchange"))
    
    async def _show_open_deal(self, query, crypto):
        """Показать форму открытия сделки"""
        text = f"Открыть сделку с {crypto}.\n\nВведите параметры сделки:"
        await query.edit_message_text(text, reply_markup=self.keyboards.back_to("exchange"))