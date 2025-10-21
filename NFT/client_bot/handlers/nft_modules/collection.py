# client_bot/handlers/nft/collection.py - ОБРАБОТЧИКИ КОЛЛЕКЦИЙ

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from ..base import BaseHandler, IMAGES
import logging

logger = logging.getLogger(__name__)


class NFTCollectionHandler(BaseHandler):
    """Обработчики NFT коллекций"""
    
    async def show_nft_market(self, query):
        """Показать NFT маркет"""
        user = self.db.get_user(query.from_user.id)
        lang = user.get('language', 'ru')
        
        text = self.messages.NFT_MARKET
        await self._show_with_image(query, text, self.keyboards.nft_market(lang), 'nft_market')
    
    async def send_collection_details(self, update: Update, context: ContextTypes.DEFAULT_TYPE, collection_id: str):
        """Отправить детали NFT коллекции с фото и кнопками"""
        try:
            # Получаем данные пользователя для языка
            user = self.db.get_user(update.effective_user.id)
            lang = user.get('language', 'ru')
            
            collections = self.db.get_nft_collections()
            collection = collections.get(collection_id)
            
            if collection:
                # Форматируем объём торгов
                volume_ton = f"{collection['volume']:,.4f}".replace(',', ' ')
                volume_rub = f"{collection.get('volume_rub', 0):,.0f}".replace(',', ' ')
                
                # Создаем текст с ссылкой на название
                text = f"""🎆 NFT Коллекция <a href="https://getgems.io/collection/{collection_id}">{collection['name']}</a>

Объём: {volume_ton} TON ({volume_rub}₽)"""
                
                # 3 кнопки
                if lang == 'ru':
                    btn_select = f"Выбрать токен ({collection['count']} шт)"
                    btn_desc = "Описание"
                    btn_back = "< Назад"
                else:
                    btn_select = f"Select token ({collection['count']} pcs)"
                    btn_desc = "Description"
                    btn_back = "< Back"
                
                keyboard = [
                    [InlineKeyboardButton(
                        btn_select, 
                        switch_inline_query_current_chat=f"NFT_token?collection={collection_id}&search="
                    )],
                    [InlineKeyboardButton(btn_desc, callback_data=f"nft_desc_{collection_id}")],
                    [InlineKeyboardButton(btn_back, callback_data="nft_market")]
                ]
                
                # Отправляем с изображением
                if collection.get('image'):
                    try:
                        await update.message.reply_photo(
                            photo=collection['image'],
                            caption=text,
                            reply_markup=InlineKeyboardMarkup(keyboard),
                            parse_mode='HTML'
                        )
                    except Exception as e:
                        logger.error(f"Ошибка отправки фото: {e}")
                        await update.message.reply_text(
                            text, 
                            reply_markup=InlineKeyboardMarkup(keyboard),
                            parse_mode='HTML',
                            disable_web_page_preview=True
                        )
                else:
                    await update.message.reply_text(
                        text, 
                        reply_markup=InlineKeyboardMarkup(keyboard),
                        parse_mode='HTML',
                        disable_web_page_preview=True
                    )
            else:
                await update.message.reply_text("Коллекция не найдена." if lang == 'ru' else "Collection not found.")
        
        except Exception as e:
            logger.error(f"Ошибка показа NFT коллекции: {e}")
            import traceback
            traceback.print_exc()
            await update.message.reply_text("Ошибка загрузки коллекции." if lang == 'ru' else "Error loading collection.")
    
    async def show_description(self, query, collection_id: str):
        """Показать описание коллекции"""
        try:
            user = self.db.get_user(query.from_user.id)
            lang = user.get('language', 'ru')
            
            collections = self.db.get_nft_collections()
            collection = collections.get(collection_id)
            
            if collection:
                volume_ton = f"{collection['volume']:,.2f}".replace(',', ' ')
                volume_rub = f"{collection.get('volume_rub', 0):,.0f}".replace(',', ' ')
                min_price_ton = f"{collection['min_price']:.4f}"
                min_price_rub = f"{collection.get('min_price_rub', 0):,.2f}".replace(',', ' ')
                
                if lang == 'ru':
                    text = f"""Описание коллекции {collection['name']}

{collection.get('description', 'Описание отсутствует.')}

━━━━━━━━━━━━━━━━━━━━
Статистика коллекции:

Количество NFT: {collection['count']} шт
Минимальная цена: {min_price_ton} TON ({min_price_rub}₽)
Объём торгов: {volume_ton} TON ({volume_rub}₽)
Блокчейн: {collection['currency']}"""
                else:
                    text = f"""Description of {collection['name']} collection

{collection.get('description', 'No description available.')}

━━━━━━━━━━━━━━━━━━━━
Collection statistics:

NFT count: {collection['count']} pcs
Minimum price: {min_price_ton} TON ({min_price_rub}₽)
Trading volume: {volume_ton} TON ({volume_rub}₽)
Blockchain: {collection['currency']}"""
                
                btn_back = "< Назад к коллекции" if lang == 'ru' else "< Back to collection"
                keyboard = [[InlineKeyboardButton(btn_back, callback_data=f"nft_back_to_{collection_id}")]]
                
                await query.edit_message_caption(
                    caption=text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                text = "Коллекция не найдена." if lang == 'ru' else "Collection not found."
                btn_back = "< Назад" if lang == 'ru' else "< Back"
                await query.edit_message_caption(
                    caption=text,
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(btn_back, callback_data="nft_market")]])
                )
        
        except Exception as e:
            logger.error(f"Ошибка показа описания: {e}")
            import traceback
            traceback.print_exc()
    
    async def show_collection_back(self, query, collection_id: str):
        """Вернуться к коллекции после просмотра описания"""
        try:
            user = self.db.get_user(query.from_user.id)
            lang = user.get('language', 'ru')
            
            collections = self.db.get_nft_collections()
            collection = collections.get(collection_id)
            
            if collection:
                volume_ton = f"{collection['volume']:,.4f}".replace(',', ' ')
                volume_rub = f"{collection.get('volume_rub', 0):,.0f}".replace(',', ' ')
                
                text = f"""🎆 NFT Коллекция <a href="https://getgems.io/collection/{collection_id}">{collection['name']}</a>

Объём: {volume_ton} TON ({volume_rub}₽)"""
                
                if lang == 'ru':
                    btn_select = f"Выбрать токен ({collection['count']} шт)"
                    btn_desc = "Описание"
                    btn_back = "< Назад"
                else:
                    btn_select = f"Select token ({collection['count']} pcs)"
                    btn_desc = "Description"
                    btn_back = "< Back"
                
                keyboard = [
                    [InlineKeyboardButton(
                        btn_select, 
                        switch_inline_query_current_chat=f"NFT_token?collection={collection_id}&search="
                    )],
                    [InlineKeyboardButton(btn_desc, callback_data=f"nft_desc_{collection_id}")],
                    [InlineKeyboardButton(btn_back, callback_data="nft_market")]
                ]
                
                await query.edit_message_caption(
                    caption=text,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode='HTML'
                )
        
        except Exception as e:
            logger.error(f"Ошибка возврата к коллекции: {e}")