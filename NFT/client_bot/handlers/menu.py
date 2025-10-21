# client_bot/handlers/menu.py - ИСПРАВЛЕННАЯ ВЕРСИЯ (БЕЗ НОВЫХ ОКОН)

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from .base import BaseHandler, IMAGES
from client_bot.messages import ButtonTexts
import logging

logger = logging.getLogger(__name__)


class MenuHandler(BaseHandler):
    """Обработчики главного меню, кабинета и настроек"""
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        user_data = self.db.get_user(user.id)
        lang = user_data.get('language', 'ru')
        
        if update.message:
            try:
                # Отправляем только картинку с кнопками, БЕЗ текста
                message = await update.message.reply_photo(
                    photo=IMAGES['main'],
                    caption=None,  # БЕЗ ТЕКСТА!
                    reply_markup=self.keyboards.main_menu(lang)
                )
                context.user_data['menu_message_id'] = message.message_id
            except Exception as e:
                logger.error(f"Ошибка отправки главного меню: {e}")
                message = await update.message.reply_text(
                    "Главное меню",
                    reply_markup=self.keyboards.main_menu(lang)
                )
                context.user_data['menu_message_id'] = message.message_id
        else:
            await update.callback_query.edit_message_text(
                "Главное меню",
                reply_markup=self.keyboards.main_menu(lang)
            )
    
    async def _show_main_menu(self, query):
        """Показать главное меню"""
        user = self.db.get_user(query.from_user.id)
        lang = user.get('language', 'ru')
        
        try:
            # Если сообщение с фото - меняем медиа
            if query.message.photo:
                from telegram import InputMediaPhoto
                await query.edit_message_media(
                    media=InputMediaPhoto(media=IMAGES['main'], caption=None),
                    reply_markup=self.keyboards.main_menu(lang)
                )
            else:
                # Если текстовое - отправляем новое с фото
                await query.message.reply_photo(
                    photo=IMAGES['main'],
                    caption=None,
                    reply_markup=self.keyboards.main_menu(lang)
                )
                try:
                    await query.message.delete()
                except:
                    pass
        except Exception as e:
            logger.error(f"Ошибка показа главного меню: {e}")
            await query.edit_message_text("Главное меню", reply_markup=self.keyboards.main_menu(lang))
    
    async def _show_cabinet(self, query, user):
        """Показать личный кабинет"""
        user_id = user['id']
        balance = user.get('balance', 0)
        volume = user.get('transactions_volume', 0)
        currency = user.get('currency', 'RUB')
        lang = user.get('language', 'ru')
        
        # Конвертируем суммы в валюту пользователя
        from shared.currency import CurrencyConverter
        from shared.localization import Localization
        
        balance_converted = CurrencyConverter.convert(balance, 'RUB', currency)
        volume_converted = CurrencyConverter.convert(volume, 'RUB', currency)
        
        balance_str = CurrencyConverter.format_amount(balance_converted, currency)
        volume_str = CurrencyConverter.format_amount(volume_converted, currency)
        
        loc = Localization()
        
        text = f"""{loc.get('cabinet_title', lang)}

{loc.get('user_id', lang)}: {user_id}
{loc.get('spot_account', lang)}: {balance_str}

{loc.get('transaction_volume', lang)}: {volume_str}

⚠️ {user.get('status', loc.get('initial_status', lang))}"""
        
        await self._show_with_image(query, text, self.keyboards.cabinet(lang), 'cabinet')
    
    async def _show_settings(self, query):
        """Показать настройки"""
        user = self.db.get_user(query.from_user.id)
        current_lang = user.get('language', 'ru')
        current_currency = user.get('currency', 'RUB')
        
        lang_flag = "🇷🇺" if current_lang == 'ru' else "🇬🇧"
        lang_text = "Русский" if current_lang == 'ru' else "English"
        
        from shared.currency import CurrencyConverter
        currency_symbol = CurrencyConverter.get_symbol(current_currency)
        
        text = f"""⚙️ Здесь вы можете настроить взаимодействие с ботом.

Текущий язык: {lang_flag} {lang_text}
Текущая валюта: {current_currency} ({currency_symbol})"""
        
        keyboard = [
            [InlineKeyboardButton(f"{lang_flag} Язык бота", callback_data="settings_lang")],
            [InlineKeyboardButton(f"🏦 Валюта — {current_currency}", callback_data="settings_currency")],
            [InlineKeyboardButton("< Назад", callback_data="main")]
        ]
        
        await self._show_with_image(query, text, InlineKeyboardMarkup(keyboard), 'settings')
    
    async def _show_language_select(self, query):
        """Показать выбор языка - БЕЗ НОВОГО ОКНА"""
        user = self.db.get_user(query.from_user.id)
        current_lang = user.get('language', 'ru')
        current_currency = user.get('currency', 'RUB')
        
        from shared.currency import CurrencyConverter
        currency_symbol = CurrencyConverter.get_symbol(current_currency)
        
        text = f"""⚙️ Здесь вы можете настроить взаимодействие с ботом.

Выберите язык бота:"""
        
        keyboard = [
            [InlineKeyboardButton(
                "✅ 🇷🇺 Русский" if current_lang == 'ru' else "🇷🇺 Русский",
                callback_data="lang_ru"
            )],
            [InlineKeyboardButton(
                "✅ 🇬🇧 English" if current_lang == 'en' else "🇬🇧 English",
                callback_data="lang_en"
            )],
            [InlineKeyboardButton("< Назад", callback_data="settings")]
        ]
        
        # ВАЖНО: Редактируем ТЕКУЩЕЕ сообщение, не создаем новое
        try:
            if query.message.photo:
                # Если есть фото - редактируем caption
                await query.edit_message_caption(
                    caption=text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                # Если текст - редактируем текст
                await query.edit_message_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
        except Exception as e:
            logger.error(f"Ошибка показа выбора языка: {e}")
    
    async def _set_language(self, query, user, lang):
        """Установить язык - БЕЗ НОВОГО ОКНА"""
        user_id = int(user['id'])
        self.db.update_user(user_id, {'language': lang})
        
        lang_name = "Русский" if lang == "ru" else "English"
        await query.answer(f"Язык изменен на {lang_name}", show_alert=False)
        
        # Возвращаемся в настройки БЕЗ создания нового сообщения
        await self._show_settings(query)
    
    async def _show_currency_select(self, query):
        """Показать выбор валюты - БЕЗ НОВОГО ОКНА"""
        user = self.db.get_user(query.from_user.id)
        current_currency = user.get('currency', 'RUB')
        
        text = f"""⚙️ Здесь вы можете настроить взаимодействие с ботом.

Выберите валюту бота:"""
        
        currencies = ['RUB', 'UAH', 'KZT', 'USD', 'EUR']
        keyboard = []
        
        for curr in currencies:
            button_text = f"✅ {curr}" if curr == current_currency else curr
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"curr_{curr.lower()}")])
        
        keyboard.append([InlineKeyboardButton("< Назад", callback_data="settings")])
        
        # ВАЖНО: Редактируем ТЕКУЩЕЕ сообщение
        try:
            if query.message.photo:
                await query.edit_message_caption(
                    caption=text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await query.edit_message_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
        except Exception as e:
            logger.error(f"Ошибка показа выбора валюты: {e}")
    
    async def _set_currency(self, query, user, currency):
        """Установить валюту - БЕЗ НОВОГО ОКНА"""
        user_id = int(user['id'])
        self.db.update_user(user_id, {'currency': currency.upper()})
        
        await query.answer(f"Валюта изменена на {currency.upper()}", show_alert=False)
        
        # Возвращаемся в настройки БЕЗ создания нового сообщения
        await self._show_settings(query)
    
    async def _show_info(self, query):
        """Показать информацию"""
        text = self.messages.get_info_text()
        await self._show_with_image(query, text, self.keyboards.info(), 'info')
    
    async def _show_agreement(self, query):
        """Показать пользовательское соглашение"""
        text = "Пользовательское соглашение..."
        await self._show_text_only(query, text, self.keyboards.back_to("info"))
    
    async def _show_news(self, query):
        """Показать новости"""
        text = "Последние новости..."
        await self._show_text_only(query, text, self.keyboards.back_to("info"))