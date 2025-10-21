# client_bot/handlers/nft/__init__.py

from .collection import NFTCollectionHandler
from .token import NFTTokenHandler
from .purchase import NFTPurchaseHandler
from .creation import NFTCreationHandler

# ВАЖНО: Импортируем NFTHandler из родительской директории
import sys
import os

# Добавляем путь к handlers
handlers_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if handlers_path not in sys.path:
    sys.path.insert(0, handlers_path)

__all__ = [
    'NFTCollectionHandler',
    'NFTTokenHandler',
    'NFTPurchaseHandler',
    'NFTCreationHandler',
]