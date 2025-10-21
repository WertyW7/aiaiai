# manager_bot/main.py - С улучшенным логированием

import logging
import sys
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    stream=sys.stdout  # Явно выводим в консоль
)
logger = logging.getLogger(__name__)

# Импорт с обработкой ошибок
try:
    from manager_bot.handlers import ManagerHandlers
    from config.tokens import MANAGER_BOT_TOKEN
    logger.info("Модули успешно импортированы")
except ImportError as e:
    logger.error(f"Ошибка импорта: {e}")
    sys.exit(1)


def main():
    """Запуск панели менеджера"""
    
    try:
        logger.info("Начало запуска панели менеджера...")
        
        # Проверка токена
        if not MANAGER_BOT_TOKEN or MANAGER_BOT_TOKEN == 'YOUR_MANAGER_BOT_TOKEN_HERE':
            logger.error("MANAGER_BOT_TOKEN не установлен в config/tokens.py или .env файле!")
            sys.exit(1)
        
        logger.info(f"Токен загружен: {MANAGER_BOT_TOKEN[:10]}...")
        
        # Создание приложения
        application = Application.builder().token(MANAGER_BOT_TOKEN).build()
        logger.info("Application создан")
        
        # Инициализация обработчиков
        handlers = ManagerHandlers()
        logger.info("Handlers инициализированы")
        
        # Регистрация команд
        application.add_handler(CommandHandler("start", handlers.start))
        logger.info("CommandHandler зарегистрирован")
        
        # Регистрация обработчиков кнопок
        application.add_handler(CallbackQueryHandler(handlers.button_handler))
        logger.info("CallbackQueryHandler зарегистрирован")
        
        # Регистрация обработчиков текстовых сообщений
        application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            handlers.message_handler
        ))
        logger.info("MessageHandler зарегистрирован")
        
        # Запуск бота
        logger.info("=" * 50)
        logger.info("Панель менеджера запущена и готова к работе!")
        logger.info("Отправьте /start боту в Telegram")
        logger.info("=" * 50)
        
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()