# client_bot/handlers/nft_modules/token.py - ОБРАБОТЧИКИ ТОКЕНОВ (ПОЛНАЯ ВЕРСИЯ)

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from ..base import BaseHandler
import logging

logger = logging.getLogger(__name__)


class NFTTokenHandler(BaseHandler):
    """Обработчики NFT токенов"""
    
    async def send_token_details(self, update: Update, context: ContextTypes.DEFAULT_TYPE, token_data: str):
        """Отправить детали конкретного NFT токена"""
        try:
            user = self.db.get_user(update.effective_user.id)
            lang = user.get('language', 'ru')
            
            logger.info(f"📥 Получен token_data: {token_data}")
            
            # Парсим данные токена: collection_id_tokennum
            parts = token_data.rsplit('_', 1)
            if len(parts) != 2:
                logger.error(f"❌ Неверный формат token_data: {token_data}")
                text = "Неверный формат токена." if lang == 'ru' else "Invalid token format."
                await update.message.reply_text(text)
                return
            
            collection_id = parts[0]
            token_num = parts[1]
            logger.info(f"📦 Collection ID: {collection_id}, Token Num: {token_num}")
            
            # Получаем коллекцию
            collections = self.db.get_nft_collections()
            collection = collections.get(collection_id)
            
            if not collection:
                logger.error(f"❌ Коллекция не найдена: {collection_id}")
                text = "Коллекция не найдена." if lang == 'ru' else "Collection not found."
                await update.message.reply_text(text)
                return
            
            # Получаем токены из коллекции С ЯЗЫКОМ
            logger.info(f"🔍 Получение токенов для коллекции {collection_id} на языке {lang}")
            tokens = await self.nft_api.get_collection_nfts(collection_id, limit=100, lang=lang)
            
            logger.info(f"✅ Получено {len(tokens)} токенов из коллекции")
            
            # Ищем конкретный токен по полному ID
            token = None
            for t in tokens:
                if t['id'] == token_data:
                    token = t
                    logger.info(f"✅ Токен найден по полному ID: {t['id']}")
                    break
            
            # Если не нашли по полному ID, ищем по имени
            if not token:
                logger.warning(f"⚠️ Токен не найден по ID {token_data}, пробуем искать по номеру")
                for t in tokens:
                    # Извлекаем номер из имени токена (например "DigiDaigaku #2888")
                    if f"#{token_num}" in t['name']:
                        token = t
                        logger.info(f"✅ Токен найден по номеру в имени: {t['name']}")
                        break
            
            if not token:
                logger.error(f"❌ Токен не найден: {token_data}")
                logger.info(f"📋 Первые 5 доступных токенов: {[t['id'] for t in tokens[:5]]}")
                text = "Токен не найден." if lang == 'ru' else "Token not found."
                await update.message.reply_text(text)
                return
            
            logger.info(f"🎨 Найден токен: {token['name']}")
            logger.info(f"🖼️ Изображение токена: {token['image']}")
            
            price_ton = f"{token['price']:.4f}"
            price_rub = f"{token['price_rub']:,.2f}".replace(',', ' ')
            
            # Форматируем атрибуты
            attributes_text = ""
            if token.get('attributes'):
                attr_title = "\n\nАтрибуты:\n" if lang == 'ru' else "\n\nAttributes:\n"
                attributes_text = attr_title
                for attr in token['attributes'][:6]:
                    attributes_text += f"  • {attr['trait_type']}: {attr['value']}\n"
            
            if lang == 'ru':
                lbl_price = "Цена"
                lbl_rarity = "Редкость"
                lbl_collection = "Коллекция"
                lbl_blockchain = "Блокчейн"
            else:
                lbl_price = "Price"
                lbl_rarity = "Rarity"
                lbl_collection = "Collection"
                lbl_blockchain = "Blockchain"
            
            text = f"""{token['name']}

{token['description']}

━━━━━━━━━━━━━━━━━━━━
{lbl_price}: {price_ton} TON ({price_rub}₽)
{lbl_rarity}: {token['rarity_localized']}
{lbl_collection}: {collection['name']}{attributes_text}

{lbl_blockchain}: TON"""
            
            if lang == 'ru':
                btn_buy = "Купить токен"
                btn_fav = "Добавить в избранное"
                btn_back = "< Назад к коллекции"
            else:
                btn_buy = "Buy token"
                btn_fav = "Add to favorites"
                btn_back = "< Back to collection"
            
            keyboard = [
                [InlineKeyboardButton(btn_buy, callback_data=f"buy_nft_{token['id']}")],
                [InlineKeyboardButton(btn_fav, callback_data=f"fav_nft_{token['id']}")],
                [InlineKeyboardButton(btn_back, callback_data=f"nft_back_to_{collection_id}")]
            ]
            
            # Отправляем с изображением токена
            try:
                logger.info(f"📤 Отправка фото токена: {token['image']}")
                await update.message.reply_photo(
                    photo=token['image'],
                    caption=text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
                logger.info("✅ Фото токена успешно отправлено")
                
                # Удаляем служебное сообщение пользователя
                try:
                    await update.message.delete()
                except Exception as del_err:
                    logger.warning(f"Не удалось удалить служебное сообщение: {del_err}")
                
            except Exception as e:
                logger.error(f"❌ Ошибка отправки фото токена: {e}")
                # Если не удалось отправить фото, отправляем текст
                await update.message.reply_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
        
        except Exception as e:
            logger.error(f"❌ Критическая ошибка показа токена: {e}")
            import traceback
            traceback.print_exc()
            text = "Ошибка загрузки токена." if lang == 'ru' else "Error loading token."
            await update.message.reply_text(text)