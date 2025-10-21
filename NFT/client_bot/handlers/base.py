# client_bot/handlers/base.py - ОБНОВЛЕННАЯ ВЕРСИЯ

from telegram import Update, InputMediaPhoto
from telegram.ext import ContextTypes
from client_bot.messages import ClientMessages
from client_bot.keyboards import ClientKeyboards
from shared.database import Database
from shared.nft_api import NFTAPIIntegration
from shared.crypto_api import CryptoAPIIntegration
import logging

logger = logging.getLogger(__name__)

# URL изображений для меню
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
    'empty': 'https://i.postimg.cc/MGZTn5nt/Chat-GPT-Image-21-2025-02-21-57.png',
}


class BaseHandler:
    """Базовый класс с общими методами и инициализацией"""
    
    def __init__(self):
        self.messages = ClientMessages()
        self.keyboards = ClientKeyboards()
        self.db = Database()
        self.nft_api = NFTAPIIntegration()
        self.crypto_api = CryptoAPIIntegration()
    
    async def _show_with_image(self, query, text: str, keyboard, image_key: str):
        """Универсальная функция для показа меню с изображением"""
        try:
            # Получаем правильную картинку для этого меню
            image_url = IMAGES.get(image_key, IMAGES['main'])
            
            # Проверяем, есть ли у текущего сообщения медиа
            if query.message.photo:
                # Если есть фото, используем edit_message_media
                from telegram import InputMediaPhoto
                await query.edit_message_media(
                    media=InputMediaPhoto(media=image_url, caption=text if text else None),
                    reply_markup=keyboard
                )
            else:
                # Если нет фото, отправляем новое сообщение с фото
                await query.message.reply_photo(
                    photo=image_url,
                    caption=text if text else None,
                    reply_markup=keyboard
                )
                # Удаляем старое сообщение
                try:
                    await query.message.delete()
                except:
                    pass
        except Exception as e:
            logger.error(f"Ошибка отправки изображения: {e}")
            try:
                await query.edit_message_text(text, reply_markup=keyboard)
            except:
                pass
    
    async def _show_text_only(self, query, text: str, keyboard):
        """Показать только текст без изображения"""
        try:
            # Если сообщение имеет фото, отправляем новое текстовое
            if query.message.photo:
                await query.message.reply_text(text, reply_markup=keyboard)
                try:
                    await query.message.delete()
                except:
                    pass
            else:
                await query.edit_message_text(text, reply_markup=keyboard)
        except Exception as e:
            logger.error(f"Ошибка редактирования текста: {e}")