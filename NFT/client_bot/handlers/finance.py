# client_bot/handlers/finance.py

from telegram import Update
from telegram.ext import ContextTypes
from .base import BaseHandler
import logging

logger = logging.getLogger(__name__)


class FinanceHandler(BaseHandler):
    """Обработчики пополнения и вывода средств"""
    
    async def _show_deposit_methods(self, query):
        """Показать методы пополнения"""
        text = self.messages.DEPOSIT_METHODS
        await self._show_with_image(query, text, self.keyboards.deposit_methods(), 'deposit')
    
    async def _show_deposit_card(self, query):
        """Показать форму пополнения картой"""
        settings = self.db.get_settings()
        text = self.messages.DEPOSIT_CARD.format(
            min_amount=settings.get('min_deposit', 2000)
        )
        await self._show_with_image(query, text, self.keyboards.back_to("deposit"), 'deposit_card')
    
    async def _show_deposit_crypto(self, query):
        """Показать выбор криптовалюты"""
        text = self.messages.DEPOSIT_CRYPTO_SELECT
        await self._show_with_image(query, text, self.keyboards.crypto_list(), 'deposit_crypto')
    
    async def _show_crypto_wallet(self, query, crypto):
        """Показать адрес крипто-кошелька"""
        settings = self.db.get_settings()
        wallet = settings.get('crypto_wallet', 'Не установлен')
        
        text = f"""Кошелек {crypto} (TRC-20):
{wallet}

После отправки средств, они автоматически зачислятся на ваш баланс.

Минимальная сумма: {settings.get('min_deposit', 2000)}₽"""
        
        await query.edit_message_text(text, reply_markup=self.keyboards.back_to("deposit_crypto"))
    
    async def _show_deposit_promo(self, query):
        """Показать форму ввода промокода"""
        text = "Введите промокод:"
        await self._show_with_image(query, text, self.keyboards.back_to("deposit"), 'deposit_promo')
    
    async def _show_withdraw_methods(self, query):
        """Показать методы вывода"""
        text = self.messages.WITHDRAW_METHODS
        await self._show_with_image(query, text, self.keyboards.withdraw_methods(), 'withdraw')
    
    async def _show_withdraw_card(self, query):
        """Показать форму вывода на карту"""
        text = "Введите номер карты и сумму вывода:"
        await self._show_with_image(query, text, self.keyboards.back_to("withdraw"), 'withdraw_card')
    
    async def _show_withdraw_sbp(self, query):
        """Показать форму вывода через СБП"""
        text = "Введите номер телефона и сумму вывода:"
        await self._show_with_image(query, text, self.keyboards.back_to("withdraw"), 'withdraw_sbp')
    
    async def _show_withdraw_crypto(self, query):
        """Показать форму вывода на криптокошелек"""
        text = "Введите адрес кошелька и сумму вывода:"
        await self._show_with_image(query, text, self.keyboards.back_to("withdraw"), 'withdraw_crypto')
    
    async def _process_deposit_amount(self, update, context, text):
        """Обработка суммы пополнения"""
        try:
            amount = float(text)
            settings = self.db.get_settings()
            min_amount = settings.get('min_deposit', 2000)
            
            if amount < min_amount:
                await update.message.reply_text(f"Минимальная сумма: {min_amount}₽")
                return
            
            context.user_data['deposit_amount'] = amount
            context.user_data['awaiting'] = 'deposit_proof'
            
            card = settings.get('card_requisites', 'Не установлены')
            text = f"""Переведите {amount}₽ на карту:
{card}

После перевода отправьте скриншот чека."""
            
            await update.message.reply_text(text)
        except ValueError:
            await update.message.reply_text("Введите корректную сумму.")
    
    async def _process_promo_code(self, update, context, text):
        """Обработка промокода"""
        await update.message.reply_text("Промокод не найден.")
        context.user_data.clear()
    
    async def _process_withdraw_card(self, update, context, text):
        """Обработка вывода на карту"""
        await update.message.reply_text("Заявка на вывод отправлена.")
        context.user_data.clear()
    
    async def _process_withdraw_sbp(self, update, context, text):
        """Обработка вывода через СБП"""
        await update.message.reply_text("Заявка на вывод отправлена.")
        context.user_data.clear()
    
    async def _process_withdraw_crypto(self, update, context, text):
        """Обработка вывода на криптокошелек"""
        await update.message.reply_text("Заявка на вывод отправлена.")
        context.user_data.clear()
    
    async def photo_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик фотографий (чеки пополнения)"""
        awaiting = context.user_data.get('awaiting')
        
        if awaiting == 'deposit_proof':
            user_id = update.effective_user.id
            amount = context.user_data.get('deposit_amount', 0)
            
            deposit = {
                'user_id': str(user_id),
                'amount': amount,
                'method': 'card',
                'photo_id': update.message.photo[-1].file_id
            }
            
            deposit_id = self.db.add_pending_deposit(deposit)
            
            await update.message.reply_text(
                "Заявка на пополнение отправлена!\n\nОжидайте подтверждения от менеджера."
            )
            
            context.user_data.clear()