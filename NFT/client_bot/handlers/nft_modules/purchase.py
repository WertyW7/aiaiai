# client_bot/handlers/nft/purchase.py - ПОКУПКА И ИЗБРАННОЕ

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from ..base import BaseHandler
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class NFTPurchaseHandler(BaseHandler):
    """Обработчики покупки и избранного NFT"""
    
    async def handle_buy_nft(self, query, token_id: str):
        """Обработка покупки NFT токена"""
        try:
            user = self.db.get_user(query.from_user.id)
            lang = user.get('language', 'ru')
            
            # Парсим collection_id из token_id
            collection_id = token_id.rsplit('_', 1)[0]
            
            # Получаем информацию о токене
            tokens = await self.nft_api.get_collection_nfts(collection_id, limit=200, lang=lang)
            token = next((t for t in tokens if t.get('id') == token_id), None)
            for t in tokens:
                if t['id'] == token_id:
                    token = t
                    break
            
            if not token:
                text = "Токен не найден" if lang == 'ru' else "Token not found"
                await query.answer(text, show_alert=True)
                return
            
            balance = user.get('balance', 0)
            price_rub = token['price_rub']
            
            # Проверяем баланс
            if balance < price_rub:
                if lang == 'ru':
                    text = f"Недостаточно средств!\nТребуется: {price_rub:,.2f}₽\nВаш баланс: {balance:,.2f}₽"
                else:
                    text = f"Insufficient funds!\nRequired: {price_rub:,.2f}₽\nYour balance: {balance:,.2f}₽"
                await query.answer(text, show_alert=True)
                return
            
            # "Покупаем" токен
            new_balance = balance - price_rub
            self.db.update_user(query.from_user.id, {'balance': new_balance})
            
            # Добавляем токен в коллекцию пользователя
            nft_owned = user.get('nft_owned', [])
            nft_owned.append({
                'id': token['id'],
                'name': token['name'],
                'collection': collection_id,
                'price_paid': price_rub,
                'purchased_at': datetime.now().isoformat(),
                'image': token['image']
            })
            self.db.update_user(query.from_user.id, {'nft_owned': nft_owned})
            
            # Добавляем транзакцию
            self.db.add_transaction(query.from_user.id, {
                'type': 'Покупка NFT' if lang == 'ru' else 'NFT Purchase',
                'amount': -price_rub,
                'nft_name': token['name'],
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            if lang == 'ru':
                answer_text = f"Поздравляем с покупкой!\n{token['name']} теперь ваш!\nСписано: {price_rub:,.2f}₽"
            else:
                answer_text = f"Congratulations on your purchase!\n{token['name']} is now yours!\nCharged: {price_rub:,.2f}₽"
            
            await query.answer(answer_text, show_alert=True)
            
            # Обновляем сообщение
            if lang == 'ru':
                text = f"""Покупка успешно завершена!

{token['name']}
Цена: {token['price']:.4f} TON ({price_rub:,.2f}₽)

Токен добавлен в вашу коллекцию.
Новый баланс: {new_balance:,.2f}₽"""
                btn_my_nft = "Мои NFT"
                btn_market = "Вернуться в маркет"
            else:
                text = f"""Purchase completed successfully!

{token['name']}
Price: {token['price']:.4f} TON ({price_rub:,.2f}₽)

Token added to your collection.
New balance: {new_balance:,.2f}₽"""
                btn_my_nft = "My NFT"
                btn_market = "Return to market"
            
            keyboard = [
                [InlineKeyboardButton(btn_my_nft, callback_data="purchased_nft")],
                [InlineKeyboardButton(btn_market, callback_data="nft_market")]
            ]
            
            await query.edit_message_caption(
                caption=text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        
        except Exception as e:
            logger.error(f"Ошибка покупки NFT: {e}")
            import traceback
            traceback.print_exc()
            text = "Ошибка при покупке" if lang == 'ru' else "Purchase error"
            await query.answer(text, show_alert=True)
    
    async def handle_favorite_nft(self, query, token_id: str):
        """Добавление NFT в избранное"""
        try:
            user = self.db.get_user(query.from_user.id)
            lang = user.get('language', 'ru')
            
            # Парсим collection_id из token_id
            collection_id = token_id.rsplit('_', 1)[0]
            
            # Получаем информацию о токене
            tokens = await self.nft_api.get_collection_nfts(collection_id, limit=200, lang=lang)
            token = next((t for t in tokens if t.get('id') == token_id), None)
            for t in tokens:
                if t['id'] == token_id:
                    token = t
                    break
            
            if not token:
                text = "Токен не найден" if lang == 'ru' else "Token not found"
                await query.answer(text, show_alert=True)
                return
            
            saved_nft = user.get('saved_nft', [])
            
            # Проверяем, не добавлен ли уже
            already_saved = any(nft['id'] == token_id for nft in saved_nft)
            
            if already_saved:
                text = "Этот NFT уже в избранном" if lang == 'ru' else "This NFT is already in favorites"
                await query.answer(text, show_alert=True)
                return
            
            # Добавляем в избранное
            saved_nft.append({
                'id': token['id'],
                'name': token['name'],
                'collection': collection_id,
                'image': token['image'],
                'price': token['price'],
                'added_at': datetime.now().isoformat()
            })
            
            self.db.update_user(query.from_user.id, {'saved_nft': saved_nft})
            
            if lang == 'ru':
                text = f"{token['name']} добавлен в избранное!"
            else:
                text = f"{token['name']} added to favorites!"
            
            await query.answer(text, show_alert=True)
        
        except Exception as e:
            logger.error(f"Ошибка добавления в избранное: {e}")
            text = "Ошибка" if lang == 'ru' else "Error"
            await query.answer(text, show_alert=True)