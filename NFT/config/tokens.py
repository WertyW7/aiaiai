import os
from pathlib import Path
from dotenv import load_dotenv

# Загрузка переменных из .env файла
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(env_path)

# Токен клиентского бота
CLIENT_BOT_TOKEN = os.getenv('CLIENT_BOT_TOKEN', '8266298284:AAHBQuPQ-KBfS--VimDQStJcrWvJKnRigMk')

# Токен бота панели менеджера
MANAGER_BOT_TOKEN = os.getenv('MANAGER_BOT_TOKEN', '8266106772:AAFN79IX1V-V8p3aGx-ve58aC3lHhrWk1Kw')

# ID администратора
ADMIN_ID = int(os.getenv('ADMIN_ID', '6858719544'))

# Username клиентского бота
CLIENT_BOT_USERNAME = os.getenv('CLIENT_BOT_USERNAME', '@MexcGlobal11_bot')

# Username бота поддержки
SUPPORT_BOT_USERNAME = os.getenv('SUPPORT_BOT_USERNAME', '@MexcSupportsBot')

