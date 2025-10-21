# client_bot/handlers/nft/creation.py - СОЗДАНИЕ ПЕРСОНАЛЬНЫХ КОЛЛЕКЦИЙ

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from ..base import BaseHandler, IMAGES
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class NFTCreationHandler(BaseHandler):
    """Обработчики создания персональных NFT коллекций"""
    
    async def handle_personal_collection_creation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка создания персональной NFT коллекции"""
        user = self.db.get_user(update.effective_user.id)
        lang = user.get('language', 'ru')
        
        if lang == 'ru':
            text = "Создать персональную NFT-коллекцию"
            btn_create = "Создать персональную NFT-коллекцию"
            btn_back = "< Назад"
        else:
            text = "Create personal NFT collection"
            btn_create = "Create personal NFT collection"
            btn_back = "< Back"
        
        keyboard = [
            [InlineKeyboardButton(btn_create, callback_data="create_nft_start")],
            [InlineKeyboardButton(btn_back, callback_data="nft_market")]
        ]
        
        try:
            await update.message.reply_photo(
                photo=IMAGES['nft_market'],
                caption=text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            # Удаляем сообщение пользователя
            try:
                await update.message.delete()
            except:
                pass
        except:
            await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    async def start_nft_collection_creation(self, query, context):
        """Начало создания коллекции - выбор блокчейна"""
        user = self.db.get_user(query.from_user.id)
        lang = user.get('language', 'ru')
        
        if lang == 'ru':
            text = """Создание персональной NFT-коллекции

Пожалуйста, выберите блокчейн, на котором вы хотите создать свою NFT-коллекцию."""
            btn_ton = "The Open Network (TON)"
            btn_back = "< Назад"
        else:
            text = """Creating personal NFT collection

Please select the blockchain on which you want to create your NFT collection."""
            btn_ton = "The Open Network (TON)"
            btn_back = "< Back"
        
        keyboard = [
            [InlineKeyboardButton(btn_ton, callback_data="create_nft_ton")],
            [InlineKeyboardButton(btn_back, callback_data="nft_market")]
        ]
        
        await query.edit_message_caption(
            caption=text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def start_nft_collection_ton(self, query, context):
        """Создание коллекции на TON - запрос названия"""
        user = self.db.get_user(query.from_user.id)
        lang = user.get('language', 'ru')
        
        if lang == 'ru':
            text = """Создание NFT-коллекции на TON

Отлично! Давайте создадим вашу коллекцию.

Шаг 1/3: Введите название вашей коллекции"""
            btn_cancel = "Отменить"
        else:
            text = """Creating NFT collection on TON

Great! Let's create your collection.

Step 1/3: Enter your collection name"""
            btn_cancel = "Cancel"
        
        keyboard = [[InlineKeyboardButton(btn_cancel, callback_data="nft_market")]]
        
        # Сохраняем состояние
        context.user_data['nft_creation'] = {
            'step': 'name',
            'blockchain': 'TON'
        }
        
        await query.edit_message_caption(
            caption=text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def process_nft_creation_name(self, update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
        """Обработка названия коллекции"""
        try:
            user = self.db.get_user(update.effective_user.id)
            lang = user.get('language', 'ru')
            
            context.user_data['nft_creation']['name'] = name
            context.user_data['nft_creation']['step'] = 'description'
            
            if lang == 'ru':
                text = f"""Создание NFT-коллекции на TON

Название: {name}

Шаг 2/3: Введите описание вашей коллекции"""
                btn_cancel = "Отменить"
            else:
                text = f"""Creating NFT collection on TON

Name: {name}

Step 2/3: Enter your collection description"""
                btn_cancel = "Cancel"
            
            keyboard = [[InlineKeyboardButton(btn_cancel, callback_data="nft_market")]]
            
            await update.message.reply_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        except Exception as e:
            logger.error(f"Ошибка обработки названия: {e}")
    
    async def process_nft_creation_description(self, update: Update, context: ContextTypes.DEFAULT_TYPE, description: str):
        """Обработка описания коллекции"""
        try:
            user = self.db.get_user(update.effective_user.id)
            lang = user.get('language', 'ru')
            
            context.user_data['nft_creation']['description'] = description
            context.user_data['nft_creation']['step'] = 'logo'
            
            name = context.user_data['nft_creation']['name']
            
            if lang == 'ru':
                text = f"""Создание NFT-коллекции на TON

Название: {name}
Описание: {description[:100]}...

Шаг 3/3: Отправьте изображение для логотипа коллекции"""
                btn_skip = "Пропустить"
                btn_cancel = "Отменить"
            else:
                text = f"""Creating NFT collection on TON

Name: {name}
Description: {description[:100]}...

Step 3/3: Send an image for the collection logo"""
                btn_skip = "Skip"
                btn_cancel = "Cancel"
            
            keyboard = [
                [InlineKeyboardButton(btn_skip, callback_data="confirm_create_nft")],
                [InlineKeyboardButton(btn_cancel, callback_data="nft_market")]
            ]
            
            await update.message.reply_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        except Exception as e:
            logger.error(f"Ошибка обработки описания: {e}")
    
    async def process_nft_creation_logo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка логотипа коллекции"""
        try:
            photo = update.message.photo[-1]
            context.user_data['nft_creation']['logo'] = photo.file_id
            
            await self.confirm_nft_creation(update, context, from_message=True)
        except Exception as e:
            logger.error(f"Ошибка обработки логотипа: {e}")
    
    async def confirm_nft_creation(self, query_or_update, context, from_message=False):
        """Подтверждение создания коллекции"""
        try:
            # Определяем пользователя
            if from_message:
                user_id = query_or_update.message.from_user.id
            else:
                user_id = query_or_update.from_user.id
            
            user = self.db.get_user(user_id)
            lang = user.get('language', 'ru')
            
            nft_data = context.user_data.get('nft_creation', {})
            
            name = nft_data.get('name', 'Без названия' if lang == 'ru' else 'Unnamed')
            description = nft_data.get('description', 'Без описания' if lang == 'ru' else 'No description')
            blockchain = nft_data.get('blockchain', 'TON')
            has_logo = 'logo' in nft_data
            
            # Стоимость создания
            settings = self.db.get_settings()
            creation_cost = settings.get('nft_creation_cost', 100)
            creation_cost_rub = await self.nft_api.get_ton_rate() * creation_cost
            
            if lang == 'ru':
                text = f"""Подтверждение создания коллекции

Название: {name}
Описание: {description[:100]}{'...' if len(description) > 100 else ''}
Блокчейн: {blockchain}
Логотип: {'Загружен' if has_logo else 'Не загружен'}

Стоимость создания: {creation_cost} TON (~{creation_cost_rub:,.0f}₽)

Подтвердите создание коллекции."""
                btn_create = "Создать коллекцию"
                btn_change = "Изменить логотип"
                btn_cancel = "Отменить"
            else:
                text = f"""Confirm collection creation

Name: {name}
Description: {description[:100]}{'...' if len(description) > 100 else ''}
Blockchain: {blockchain}
Logo: {'Uploaded' if has_logo else 'Not uploaded'}

Creation cost: {creation_cost} TON (~{creation_cost_rub:,.0f}₽)

Confirm collection creation."""
                btn_create = "Create collection"
                btn_change = "Change logo"
                btn_cancel = "Cancel"
            
            keyboard = [
                [InlineKeyboardButton(btn_create, callback_data="finalize_create_nft")],
                [InlineKeyboardButton(btn_change, callback_data="change_nft_logo")],
                [InlineKeyboardButton(btn_cancel, callback_data="nft_market")]
            ]
            
            if from_message:
                await query_or_update.message.reply_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await query_or_update.edit_message_text(
                    text,
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
        except Exception as e:
            logger.error(f"Ошибка подтверждения создания: {e}")
    
    async def change_nft_logo(self, query, context):
        """Изменение логотипа коллекции"""
        user = self.db.get_user(query.from_user.id)
        lang = user.get('language', 'ru')
        
        context.user_data['nft_creation']['step'] = 'logo'
        
        if lang == 'ru':
            text = "Изменение логотипа\n\nОтправьте новое изображение для логотипа коллекции."
            btn_cancel = "Отменить"
        else:
            text = "Change logo\n\nSend a new image for the collection logo."
            btn_cancel = "Cancel"
        
        keyboard = [[InlineKeyboardButton(btn_cancel, callback_data="confirm_create_nft")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def finalize_nft_creation(self, query, context):
        """Финальное создание коллекции"""
        try:
            user = self.db.get_user(query.from_user.id)
            lang = user.get('language', 'ru')
            
            nft_data = context.user_data.get('nft_creation', {})
            
            # Проверяем баланс
            settings = self.db.get_settings()
            creation_cost_ton = settings.get('nft_creation_cost', 100)
            creation_cost_rub = await self.nft_api.get_ton_rate() * creation_cost_ton
            
            balance = user.get('balance', 0)
            
            if balance < creation_cost_rub:
                if lang == 'ru':
                    text = f"Недостаточно средств!\nТребуется: {creation_cost_rub:,.0f}₽\nВаш баланс: {balance:,.0f}₽"
                else:
                    text = f"Insufficient funds!\nRequired: {creation_cost_rub:,.0f}₽\nYour balance: {balance:,.0f}₽"
                await query.answer(text, show_alert=True)
                return
            
            # Списываем средства
            new_balance = balance - creation_cost_rub
            self.db.update_user(query.from_user.id, {'balance': new_balance})
            
            # Сохраняем коллекцию
            personal_collections = user.get('personal_nft_collections', [])
            new_collection = {
                'id': f"personal_{query.from_user.id}_{len(personal_collections) + 1}",
                'name': nft_data.get('name'),
                'description': nft_data.get('description'),
                'blockchain': nft_data.get('blockchain', 'TON'),
                'logo': nft_data.get('logo', ''),
                'created_at': datetime.now().isoformat(),
                'nft_count': 0,
                'owner_id': query.from_user.id
            }
            personal_collections.append(new_collection)
            self.db.update_user(query.from_user.id, {'personal_nft_collections': personal_collections})
            
            # Добавляем транзакцию
            self.db.add_transaction(query.from_user.id, {
                'type': 'Создание NFT коллекции' if lang == 'ru' else 'NFT Collection Creation',
                'amount': -creation_cost_rub,
                'nft_collection': nft_data.get('name'),
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            if lang == 'ru':
                text = f"""Коллекция успешно создана!

{nft_data.get('name')}
Блокчейн: {nft_data.get('blockchain', 'TON')}

Списано: {creation_cost_rub:,.0f}₽
Новый баланс: {new_balance:,.0f}₽

Теперь вы можете добавлять NFT токены в свою коллекцию!"""
                btn_my_collections = "Мои коллекции"
                btn_market = "NFT Маркет"
                answer_text = "Поздравляем с созданием коллекции!"
            else:
                text = f"""Collection created successfully!

{nft_data.get('name')}
Blockchain: {nft_data.get('blockchain', 'TON')}

Charged: {creation_cost_rub:,.0f}₽
New balance: {new_balance:,.0f}₽

Now you can add NFT tokens to your collection!"""
                btn_my_collections = "My collections"
                btn_market = "NFT Market"
                answer_text = "Congratulations on creating the collection!"
            
            keyboard = [
                [InlineKeyboardButton(btn_my_collections, switch_inline_query_current_chat="NFT_personal_collections")],
                [InlineKeyboardButton(btn_market, callback_data="nft_market")]
            ]
            
            await query.edit_message_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            
            # Очищаем состояние
            context.user_data.pop('nft_creation', None)
            
            await query.answer(answer_text, show_alert=True)
        
        except Exception as e:
            logger.error(f"Ошибка финального создания: {e}")
            import traceback
            traceback.print_exc()
            text = "Ошибка создания коллекции" if lang == 'ru' else "Collection creation error"
            await query.answer(text, show_alert=True)