# client_bot/handlers/nft.py - ОБЕРТКА (ИСПРАВЛЕНО)

from telegram import Update
from telegram.ext import ContextTypes
from .base import BaseHandler

import logging
logger = logging.getLogger(__name__)


class NFTHandler(BaseHandler):
    """Объединенный класс обработчиков NFT"""
    
    def __init__(self):
        super().__init__()
        self._collection_handler = None
        self._token_handler = None
        self._purchase_handler = None
        self._creation_handler = None
    
    def _get_collection_handler(self):
        if self._collection_handler is None:
            from client_bot.handlers.nft_modules.collection import NFTCollectionHandler
            self._collection_handler = NFTCollectionHandler()
            self._collection_handler.db = self.db
            self._collection_handler.nft_api = self.nft_api
            self._collection_handler.keyboards = self.keyboards
            self._collection_handler.messages = self.messages
        return self._collection_handler
    
    def _get_token_handler(self):
        if self._token_handler is None:
            from client_bot.handlers.nft_modules.token import NFTTokenHandler
            self._token_handler = NFTTokenHandler()
            self._token_handler.db = self.db
            self._token_handler.nft_api = self.nft_api
            self._token_handler.keyboards = self.keyboards
            self._token_handler.messages = self.messages
        return self._token_handler
    
    def _get_purchase_handler(self):
        if self._purchase_handler is None:
            from client_bot.handlers.nft_modules.purchase import NFTPurchaseHandler
            self._purchase_handler = NFTPurchaseHandler()
            self._purchase_handler.db = self.db
            self._purchase_handler.nft_api = self.nft_api
            self._purchase_handler.keyboards = self.keyboards
            self._purchase_handler.messages = self.messages
        return self._purchase_handler
    
    def _get_creation_handler(self):
        if self._creation_handler is None:
            from client_bot.handlers.nft_modules.creation import NFTCreationHandler
            self._creation_handler = NFTCreationHandler()
            self._creation_handler.db = self.db
            self._creation_handler.nft_api = self.nft_api
            self._creation_handler.keyboards = self.keyboards
            self._creation_handler.messages = self.messages
        return self._creation_handler
    
    # ============ COLLECTION METHODS ============
    
    async def _show_nft_market(self, query):
        return await self._get_collection_handler().show_nft_market(query)
    
    async def _send_nft_collection_details(self, update: Update, context: ContextTypes.DEFAULT_TYPE, collection_id: str):
        return await self._get_collection_handler().send_collection_details(update, context, collection_id)
    
    async def show_nft_description(self, query, collection_id: str):
        return await self._get_collection_handler().show_description(query, collection_id)
    
    async def show_nft_collection_back(self, query, collection_id: str):
        return await self._get_collection_handler().show_collection_back(query, collection_id)
    
    # ============ TOKEN METHODS ============
    
    async def _send_nft_token_details(self, update: Update, context: ContextTypes.DEFAULT_TYPE, token_data: str):
        return await self._get_token_handler().send_token_details(update, context, token_data)
    
    # ============ PURCHASE METHODS ============
    
    async def handle_buy_nft(self, query, token_id: str):
        return await self._get_purchase_handler().handle_buy_nft(query, token_id)
    
    async def handle_favorite_nft(self, query, token_id: str):
        return await self._get_purchase_handler().handle_favorite_nft(query, token_id)
    
    # ============ CREATION METHODS ============
    
    async def handle_personal_collection_creation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        return await self._get_creation_handler().handle_personal_collection_creation(update, context)
    
    async def start_nft_collection_creation(self, query, context):
        return await self._get_creation_handler().start_nft_collection_creation(query, context)
    
    async def start_nft_collection_ton(self, query, context):
        return await self._get_creation_handler().start_nft_collection_ton(query, context)
    
    async def process_nft_creation_name(self, update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
        return await self._get_creation_handler().process_nft_creation_name(update, context, name)
    
    async def process_nft_creation_description(self, update: Update, context: ContextTypes.DEFAULT_TYPE, description: str):
        return await self._get_creation_handler().process_nft_creation_description(update, context, description)
    
    async def process_nft_creation_logo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        return await self._get_creation_handler().process_nft_creation_logo(update, context)
    
    async def confirm_nft_creation(self, query_or_update, context, from_message=False):
        return await self._get_creation_handler().confirm_nft_creation(query_or_update, context, from_message)
    
    async def change_nft_logo(self, query, context):
        return await self._get_creation_handler().change_nft_logo(query, context)
    
    async def finalize_nft_creation(self, query, context):
        return await self._get_creation_handler().finalize_nft_creation(query, context)


__all__ = ['NFTHandler']