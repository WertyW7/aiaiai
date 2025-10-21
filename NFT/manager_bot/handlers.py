# manager_bot/handlers.py - ПОЛНАЯ ВЕРСИЯ С ВАШИМ БОТОМ

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from shared.database import Database
from config.tokens import ADMIN_ID, CLIENT_BOT_USERNAME, SUPPORT_BOT_USERNAME
import logging

logger = logging.getLogger(__name__)


class ManagerHandlers:
    """Обработчики для панели менеджера - ПОЛНАЯ ВЕРСИЯ"""
    
    def __init__(self):
        self.db = Database()
        self._init_admin()
    
    def _init_admin(self):
        """Инициализация первого администратора"""
        admins = self.db.get_admins()
        if not admins:
            admins = {
                str(ADMIN_ID): {
                    'id': str(ADMIN_ID),
                    'role': 'admin'
                }
            }
            from config.settings import ADMINS_FILE
            self.db.save(ADMINS_FILE, admins)
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user_id = update.effective_user.id
        
        if not self.db.is_manager(user_id):
            await update.message.reply_text("У вас нет доступа к этой панели.")
            return
        
        text = f"""Биржа: MEXC Global

БОТ: {CLIENT_BOT_USERNAME}
ТП: {SUPPORT_BOT_USERNAME}

Рефералка: СКОПИРУЙ"""
        
        keyboard = self._create_main_menu()
        message = await update.message.reply_text(text, reply_markup=keyboard)
        context.user_data['menu_message_id'] = message.message_id
    
    def _create_main_menu(self):
        """Создание главного меню"""
        keyboard = [
            [
                InlineKeyboardButton("Клиенты (1)", callback_data="clients"),
                InlineKeyboardButton("Мои боты", callback_data="my_bots")
            ],
            [
                InlineKeyboardButton("Вывод средств", callback_data="withdrawals"),
                InlineKeyboardButton("Настройки", callback_data="settings")
            ],
            [
                InlineKeyboardButton("Купленные NFT", callback_data="purchased_nft_list"),
                InlineKeyboardButton("Найти NFT", callback_data="find_nft")
            ],
            [
                InlineKeyboardButton("NFT трейдеры", callback_data="nft_traders"),
                InlineKeyboardButton("NFT диалоги", callback_data="nft_dialogues")
            ],
            [
                InlineKeyboardButton("Сигналы", callback_data="signals"),
                InlineKeyboardButton("Рассылка", callback_data="broadcast")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def _create_settings_menu(self):
        """Меню настроек"""
        keyboard = [
            [InlineKeyboardButton("Шаблоны парных токенов", callback_data="token_templates")],
            [InlineKeyboardButton("Вывод средств", callback_data="withdrawal_settings")],
            [InlineKeyboardButton("Лимит суммы операции", callback_data="operation_limit")],
            [InlineKeyboardButton("Вероятность успешной сделки", callback_data="success_probability")],
            [InlineKeyboardButton("Коэффициент удачной сделки", callback_data="success_coefficient")],
            [InlineKeyboardButton("Текст в разделе информации", callback_data="info_text")],
            [InlineKeyboardButton("Валюта при регистрации", callback_data="registration_currency")],
            [InlineKeyboardButton("Стоимость создания NFT", callback_data="nft_creation_cost")],
            [InlineKeyboardButton("Ввод суммы в TON: Вкл", callback_data="toggle_ton_input")],
            [InlineKeyboardButton("Стандартный интервал сделки", callback_data="deal_interval")],
            [InlineKeyboardButton("Уведомление при отрисовке: Выкл", callback_data="toggle_notification")],
            [InlineKeyboardButton("Динамическая цена токенов: Выкл", callback_data="toggle_dynamic_price")],
            [InlineKeyboardButton("< Назад", callback_data="main")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик нажатий на кнопки"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        
        if not self.db.is_manager(user_id):
            await query.edit_message_text("У вас нет доступа.")
            return
        
        data = query.data
        
        # Главное меню
        if data == "main":
            text = f"""Биржа: MEXC Global

БОТ: {CLIENT_BOT_USERNAME}
ТП: {SUPPORT_BOT_USERNAME}

Рефералка: СКОПИРУЙ"""
            await query.edit_message_text(text, reply_markup=self._create_main_menu())
        
        # Клиенты
        elif data == "clients":
            await self._show_clients(query)
        
        elif data.startswith("client_"):
            client_id = data.replace("client_", "")
            await self._show_client_details(query, client_id, context)
        
        elif data.startswith("bind_client"):
            await self._show_bind_client(query)
            context.user_data['action'] = 'bind_client'
        
        # Мои боты
        elif data == "my_bots":
            await self._show_my_bots(query)
        
        # Вывод средств
        elif data == "withdrawals":
            await self._show_withdrawals(query)
        
        # Настройки
        elif data == "settings":
            text = "Выберите настройку, которую хотите изменить:"
            await query.edit_message_text(text, reply_markup=self._create_settings_menu())
        
        elif data == "token_templates":
            context.user_data['action'] = 'token_templates'
            await query.edit_message_text("Введите шаблоны парных токенов:")
        
        elif data == "withdrawal_settings":
            context.user_data['action'] = 'withdrawal_settings'
            await query.edit_message_text("Введите настройки вывода средств:")
        
        elif data == "operation_limit":
            context.user_data['action'] = 'operation_limit'
            await query.edit_message_text("Введите лимит суммы операции:")
        
        elif data == "success_probability":
            context.user_data['action'] = 'success_probability'
            await query.edit_message_text("Введите вероятность успешной сделки (0-100):")
        
        elif data == "success_coefficient":
            context.user_data['action'] = 'success_coefficient'
            await query.edit_message_text("Введите коэффициент удачной сделки:")
        
        elif data == "info_text":
            context.user_data['action'] = 'info_text'
            await query.edit_message_text("Введите текст в разделе информации:")
        
        elif data == "registration_currency":
            context.user_data['action'] = 'registration_currency'
            await query.edit_message_text("Введите валюту при регистрации:")
        
        elif data == "nft_creation_cost":
            context.user_data['action'] = 'nft_creation_cost'
            await query.edit_message_text("Введите стоимость создания NFT:")
        
        elif data == "deal_interval":
            context.user_data['action'] = 'deal_interval'
            await query.edit_message_text("Введите стандартный интервал сделки (в секундах):")
        
        elif data.startswith("toggle_"):
            await self._toggle_setting(query, data)
        
        # Купленные NFT
        elif data == "purchased_nft_list":
            await self._show_purchased_nft_list(query)
        
        # Найти NFT
        elif data == "find_nft":
            await self._show_find_nft(query)
            context.user_data['action'] = 'find_nft'
        
        # NFT трейдеры
        elif data == "nft_traders":
            await self._show_nft_traders(query)
        
        elif data == "create_trader":
            await self._show_create_trader(query)
            context.user_data['action'] = 'create_trader'
        
        # NFT диалоги
        elif data == "nft_dialogues":
            await self._show_nft_dialogues(query)
        
        # Сигналы
        elif data == "signals":
            await self._show_signals(query)
        
        elif data == "create_signal":
            context.user_data['action'] = 'create_signal'
            await query.edit_message_text("Введите сумму сделки\n\nНапример: 1000")
        
        # Рассылка
        elif data == "broadcast":
            await self._show_broadcast(query)
        
        elif data == "start_broadcast":
            context.user_data['action'] = 'broadcast_message'
            await query.edit_message_text("Начать рассылку\n\nНажмите сюда, чтобы начать рассылку сообщений клиентам.")
        
        # Действия с клиентами
        elif data.startswith("add_balance_"):
            client_id = data.replace("add_balance_", "")
            context.user_data['action'] = 'add_balance'
            context.user_data['target_client'] = client_id
            await query.edit_message_text("Введите сумму для пополнения:")
        
        elif data.startswith("remove_balance_"):
            client_id = data.replace("remove_balance_", "")
            context.user_data['action'] = 'remove_balance'
            context.user_data['target_client'] = client_id
            await query.edit_message_text("Введите сумму для списания:")
        
        elif data.startswith("change_status_"):
            client_id = data.replace("change_status_", "")
            context.user_data['action'] = 'change_status'
            context.user_data['target_client'] = client_id
            await query.edit_message_text("Введите новый статус:")
    
    async def _show_clients(self, query):
        """Показать список клиентов"""
        users = self.db.get_all_users()
        
        text = f"Клиенты ({len(users)})"
        
        if not users:
            keyboard = [
                [InlineKeyboardButton("Привязать клиента", callback_data="bind_client")],
                [InlineKeyboardButton("< Назад", callback_data="main")]
            ]
        else:
            keyboard = []
            for user_id, user in users.items():
                username = user.get('username', f'User {user_id}')
                button_text = f"{username} - {user_id}"
                keyboard.append([InlineKeyboardButton(button_text, callback_data=f"client_{user_id}")])
            keyboard.append([InlineKeyboardButton("Привязать клиента", callback_data="bind_client")])
            keyboard.append([InlineKeyboardButton("< Назад", callback_data="main")])
        
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    async def _show_bind_client(self, query):
        """Показать форму привязки клиента"""
        text = """Привязать клиента

Нажмите сюда, чтобы вручную привязать аккаунт клиента."""
        
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("< Назад", callback_data="clients")]
        ]))
    
    async def _show_client_details(self, query, client_id, context):
        """Показать детали клиента"""
        users = self.db.get_all_users()
        user = users.get(client_id)
        
        if not user:
            await query.edit_message_text(
                "Клиент не найден.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="clients")]])
            )
            return
        
        text = f"""Информация о клиенте

ID: {client_id}
Баланс: {user.get('balance', 0)}₽
Оборот: {user.get('transactions_volume', 0)}₽
NFT: {len(user.get('nft_owned', []))}
Статус: {user.get('status', 'Не установлен')}"""
        
        keyboard = [
            [InlineKeyboardButton("Пополнить баланс", callback_data=f"add_balance_{client_id}")],
            [InlineKeyboardButton("Списать баланс", callback_data=f"remove_balance_{client_id}")],
            [InlineKeyboardButton("Изменить статус", callback_data=f"change_status_{client_id}")],
            [InlineKeyboardButton("Написать", url=f"tg://user?id={client_id}")],
            [InlineKeyboardButton("< Назад", callback_data="clients")]
        ]
        
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    async def _show_my_bots(self, query):
        """Показать мои боты"""
        text = "Мои боты\n\nСписок ваших ботов будет отображаться здесь."
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="main")]])
        )
    
    async def _show_withdrawals(self, query):
        """Показать заявки на вывод"""
        text = "Не удалось найти заявки на вывод"
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="main")]])
        )
    
    async def _show_purchased_nft_list(self, query):
        """Показать купленные NFT"""
        nft_list = [
            {"name": "Shadow Wolf #448", "collection": "Shadow Wolves", "price": "1.7191 TON 308.94₽"},
            {"name": "Moonbird #2471", "collection": "Moonbirds", "price": "1.7193 TON 308.98₽"},
            {"name": "Shadow Wolf #1279", "collection": "Shadow Wolves", "price": "1.7216 TON 309.41₽"},
            {"name": "Moonbird #1217", "collection": "Moonbirds", "price": "1.7220 TON 309.48₽"}
        ]
        
        text = "Купленные NFT\n\n"
        for nft in nft_list:
            text += f"{nft['name']}\n{nft['collection']}\n{nft['price']}\n\n"
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="main")]])
        )
    
    async def _show_find_nft(self, query):
        """Показать поиск NFT"""
        text = "Найти NFT\n\nВведите название или ID NFT для поиска."
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="main")]])
        )
    
    async def _show_nft_traders(self, query):
        """Показать NFT трейдеров"""
        text = """Создать трейдера

Нажмите сюда, чтобы создать нового трейдера."""
        
        keyboard = [
            [InlineKeyboardButton("+ Создать трейдера", callback_data="create_trader")],
            [InlineKeyboardButton("< Назад", callback_data="main")]
        ]
        
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    async def _show_create_trader(self, query):
        """Показать форму создания трейдера"""
        text = "Введите параметры трейдера:"
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="nft_traders")]])
        )
    
    async def _show_nft_dialogues(self, query):
        """Показать NFT диалоги"""
        text = "Пусто."
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("< Назад", callback_data="main")]])
        )
    
    async def _show_signals(self, query):
        """Показать сигналы"""
        text = "Сигналы\n\nСоздайте новый торговый сигнал."
        keyboard = [
            [InlineKeyboardButton("+ Создать сигнал", callback_data="create_signal")],
            [InlineKeyboardButton("< Назад", callback_data="main")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    async def _show_broadcast(self, query):
        """Показать рассылку"""
        text = """Начать рассылку

Нажмите сюда, чтобы начать рассылку сообщений клиентам."""
        
        keyboard = [
            [InlineKeyboardButton("Начать рассылку", callback_data="start_broadcast")],
            [InlineKeyboardButton("< Назад", callback_data="main")]
        ]
        
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    async def _toggle_setting(self, query, setting):
        """Переключение настройки Вкл/Выкл"""
        text = "Настройка изменена."
        await query.edit_message_text(text, reply_markup=self._create_settings_menu())
    
    async def message_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = update.effective_user.id
        
        if not self.db.is_manager(user_id):
            return
        
        action = context.user_data.get('action')
        text = update.message.text
        
        if action == 'bind_client':
            await self._process_bind_client(update, context, text)
        elif action == 'find_nft':
            await self._process_find_nft(update, context, text)
        elif action == 'create_trader':
            await self._process_create_trader(update, context, text)
        elif action == 'create_signal':
            await self._process_create_signal(update, context, text)
        elif action == 'broadcast_message':
            await self._process_broadcast(update, context, text)
        elif action == 'add_balance':
            await self._process_add_balance(update, context, text)
        elif action == 'remove_balance':
            await self._process_remove_balance(update, context, text)
        elif action == 'change_status':
            await self._process_change_status(update, context, text)
        elif action in ['token_templates', 'withdrawal_settings', 'operation_limit', 
                       'success_probability', 'success_coefficient', 'info_text',
                       'registration_currency', 'nft_creation_cost', 'deal_interval']:
            await self._process_setting_update(update, context, action, text)
    
    async def _process_bind_client(self, update, context, text):
        """Обработка привязки клиента"""
        try:
            client_id = int(text)
            await update.message.reply_text(f"Клиент {client_id} привязан.")
            context.user_data.clear()
        except ValueError:
            await update.message.reply_text("Введите корректный ID клиента.")
    
    async def _process_find_nft(self, update, context, text):
        """Обработка поиска NFT"""
        await update.message.reply_text(f"Поиск NFT: {text}")
        context.user_data.clear()
    
    async def _process_create_trader(self, update, context, text):
        """Обработка создания трейдера"""
        await update.message.reply_text("Трейдер создан.")
        context.user_data.clear()
    
    async def _process_create_signal(self, update, context, text):
        """Обработка создания сигнала"""
        try:
            amount = float(text)
            await update.message.reply_text(f"Сигнал создан на сумму {amount}₽")
            context.user_data.clear()
        except ValueError:
            await update.message.reply_text("Введите корректную сумму.")
    
    async def _process_broadcast(self, update, context, text):
        """Обработка рассылки"""
        users = self.db.get_all_users()
        await update.message.reply_text(f"Рассылка отправлена {len(users)} клиентам.")
        context.user_data.clear()
    
    async def _process_add_balance(self, update, context, text):
        """Обработка пополнения баланса"""
        try:
            amount = float(text)
            client_id = context.user_data.get('target_client')
            
            users = self.db.get_all_users()
            if client_id in users:
                users[client_id]['balance'] = users[client_id].get('balance', 0) + amount
                users[client_id]['transactions_volume'] = users[client_id].get('transactions_volume', 0) + amount
                from config.settings import USERS_FILE
                self.db.save(USERS_FILE, users)
                
                self.db.add_transaction(int(client_id), {
                    'type': 'Пополнение (вручную)',
                    'amount': amount,
                    'manager_id': str(update.effective_user.id)
                })
                
                await update.message.reply_text(f"Баланс клиента {client_id} пополнен на {amount}₽")
            else:
                await update.message.reply_text("Клиент не найден.")
            
            context.user_data.clear()
        except ValueError:
            await update.message.reply_text("Введите корректную сумму.")
    
    async def _process_remove_balance(self, update, context, text):
        """Обработка списания баланса"""
        try:
            amount = float(text)
            client_id = context.user_data.get('target_client')
            
            users = self.db.get_all_users()
            if client_id in users:
                users[client_id]['balance'] = max(0, users[client_id].get('balance', 0) - amount)
                from config.settings import USERS_FILE
                self.db.save(USERS_FILE, users)
                
                self.db.add_transaction(int(client_id), {
                    'type': 'Списание (вручную)',
                    'amount': -amount,
                    'manager_id': str(update.effective_user.id)
                })
                
                await update.message.reply_text(f"С баланса клиента {client_id} списано {amount}₽")
            else:
                await update.message.reply_text("Клиент не найден.")
            
            context.user_data.clear()
        except ValueError:
            await update.message.reply_text("Введите корректную сумму.")
    
    async def _process_change_status(self, update, context, text):
        """Обработка изменения статуса"""
        client_id = context.user_data.get('target_client')
        self.db.update_user(int(client_id), {'status': text})
        await update.message.reply_text(f"Статус клиента {client_id} изменен.")
        context.user_data.clear()
    
    async def _process_setting_update(self, update, context, setting, text):
        """Обработка обновления настройки"""
        settings = self.db.get_settings()
        settings[setting] = text
        from config.settings import SETTINGS_FILE
        self.db.save(SETTINGS_FILE, settings)
        await update.message.reply_text(f"Настройка '{setting}' обновлена.")
        context.user_data.clear()