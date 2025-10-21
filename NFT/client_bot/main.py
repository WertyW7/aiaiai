# client_bot/main.py - ПОЛНАЯ ВЕРСИЯ С ИСПРАВЛЕНИЯМИ

import logging
import sys
from telegram import Update, InlineQueryResultArticle, InputTextMessageContent, InlineQueryResultPhoto
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, InlineQueryHandler
import uuid
import asyncio

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

try:
    from client_bot.handlers.menu import MenuHandler
    from client_bot.handlers.finance import FinanceHandler
    from client_bot.handlers.exchange import ExchangeHandler
    from client_bot.handlers.nft import NFTHandler
    from shared.crypto_api import CryptoAPIIntegration
    from shared.nft_api import NFTAPIIntegration
    from shared.database import Database
    from config.tokens import CLIENT_BOT_TOKEN
    logger.info("Модули успешно импортированы")
except ImportError as e:
    logger.error(f"Ошибка импорта: {e}")
    sys.exit(1)

crypto_api = CryptoAPIIntegration()
nft_api = NFTAPIIntegration()
db = Database()

EMPTY_IMAGE = 'https://i.postimg.cc/MGZTn5nt/Chat-GPT-Image-21-2025-02-21-57.png'


async def inline_query_handler(update: Update, context):
    """Обработчик inline запросов С ЛОКАЛИЗАЦИЕЙ"""
    query = update.inline_query.query.lower()
    results = []
    user_id = update.inline_query.from_user.id
    
    # Получаем язык пользователя
    user = db.get_user(user_id)
    lang = user.get('language', 'ru')
    
    from config.tokens import CLIENT_BOT_USERNAME
    bot_username = CLIENT_BOT_USERNAME.replace('@', '')
    
    # 1. CRYPTO - Список криптовалют
    if 'crypto' in query:
        try:
            prices = await crypto_api.get_crypto_prices()
            
            if not prices or all(p.get('price_rub', 0) == 0 for p in prices.values()):
                prices = crypto_api._get_fallback_prices()
            
            crypto_list = [
                ('BTC', 'Bitcoin'), ('ETH', 'Ethereum'), ('LTC', 'Litecoin'),
                ('TON', 'Toncoin'), ('MATIC', 'Polygon'), ('ADA', 'Cardano'),
                ('QTUM', 'Qtum'), ('SOL', 'Solana'), ('TRX', 'TRON'),
                ('NEAR', 'NEAR'), ('DOGE', 'Dogecoin'), ('XRP', 'Ripple'),
                ('BNB', 'Binance coin'),
            ]
            
            for symbol, name in crypto_list:
                if symbol not in prices:
                    continue
                
                price_rub = prices[symbol]['price_rub']
                if price_rub == 0:
                    continue
                
                logo_url = prices[symbol].get('logo', crypto_api.get_crypto_logo(symbol))
                
                results.append(
                    InlineQueryResultArticle(
                        id=str(uuid.uuid4()),
                        title=f"{name}",
                        description=f"1 {symbol} = {crypto_api.format_price(price_rub)}₽",
                        thumb_url=logo_url,
                        input_message_content=InputTextMessageContent(f"crypto_selected_{symbol}")
                    )
                )
        
        except Exception as e:
            logger.error(f"Ошибка получения курсов: {e}")
    
    # 2. ACCOUNT_TRANSACTIONS - История транзакций
    elif 'account_transactions' in query:
        transactions = db.get_transactions(user_id)
        
        if transactions:
            for tx in transactions[-10:]:
                results.append(
                    InlineQueryResultArticle(
                        id=str(uuid.uuid4()),
                        title=f"{tx.get('type', 'Операция' if lang == 'ru' else 'Operation')}: {tx.get('amount', 0)}₽",
                        description=f"{'Дата' if lang == 'ru' else 'Date'}: {tx.get('date', 'Неизвестно' if lang == 'ru' else 'Unknown')}",
                        input_message_content=InputTextMessageContent(
                            f"{tx.get('type', 'Операция')}: {tx.get('amount', 0)}₽\n{'Дата' if lang == 'ru' else 'Date'}: {tx.get('date', 'Неизвестно')}"
                        )
                    )
                )
        else:
            caption = "Финансовые операции отсутствуют." if lang == 'ru' else "No financial transactions."
            results.append(
                InlineQueryResultPhoto(
                    id=str(uuid.uuid4()),
                    photo_url=EMPTY_IMAGE,
                    thumb_url=EMPTY_IMAGE,
                    caption=caption
                )
            )
    
    # 3. NFT_TOKEN - Токены из конкретной коллекции С ЛОКАЛИЗАЦИЕЙ И КАРТИНКАМИ
    elif 'nft_token?collection=' in query:
        try:
            parts = query.split('collection=')
            if len(parts) > 1:
                collection_part = parts[1].split('&')[0]
                collection_id = collection_part.strip()
                
                logger.info(f"🔍 Поиск токенов для коллекции: {collection_id}")
                
                # Получаем токены из коллекции С ЯЗЫКОМ
                tokens = await nft_api.get_collection_nfts(collection_id, limit=50, lang=lang)
                
                if tokens:
                    logger.info(f"✅ Найдено {len(tokens)} токенов. Первый токен: {tokens[0]['name']}, изображение: {tokens[0]['image']}")
                    
                    for token in tokens:
                        price_ton = f"{token['price']:.4f}"
                        price_rub = f"{token['price_rub']:,.0f}".replace(',', ' ')
                        
                        title = f"{token['name']}"
                        description = f"{price_ton} TON ({price_rub}₽) • {token['rarity_localized']}"
                        caption_text = f"{title}\n{price_ton} TON ({price_rub}₽)\n{token['rarity_localized']}"
                        
                        # ИСПОЛЬЗУЕМ InlineQueryResultPhoto для показа картинок
                        results.append(
                            InlineQueryResultPhoto(
                                id=str(uuid.uuid4()),
                                photo_url=token['image'],
                                thumb_url=token['image'],
                                caption=caption_text,
                                input_message_content=InputTextMessageContent(f"nft_token_selected_{token['id']}")
                            )
                        )
                    
                    logger.info(f"📤 Отправляем {len(results)} результатов с картинками")
                else:
                    logger.warning(f"⚠️ Токены не найдены для коллекции {collection_id}")
                    caption = "Токены не найдены в этой коллекции." if lang == 'ru' else "Tokens not found in this collection."
                    results.append(
                        InlineQueryResultPhoto(
                            id=str(uuid.uuid4()),
                            photo_url=EMPTY_IMAGE,
                            thumb_url=EMPTY_IMAGE,
                            caption=caption
                        )
                    )
        
        except Exception as e:
            logger.error(f"❌ Ошибка получения NFT токенов: {e}")
            import traceback
            traceback.print_exc()
    
    # 4. NFT_TRANSACTIONS - NFT операции на блокчейне
    elif 'nft_transactions' in query:
        nft_transactions = user.get('nft_transactions', [])
        
        if nft_transactions:
            for tx in nft_transactions[-10:]:
                results.append(
                    InlineQueryResultArticle(
                        id=str(uuid.uuid4()),
                        title=f"{tx.get('type', 'Операция' if lang == 'ru' else 'Operation')}: {tx.get('nft_name', 'NFT')}",
                        description=f"{tx.get('amount', 0)} TON - {tx.get('date', '')}",
                        input_message_content=InputTextMessageContent(
                            f"{tx.get('type', 'Операция')}: {tx.get('nft_name', 'NFT')}\n{'Сумма' if lang == 'ru' else 'Amount'}: {tx.get('amount', 0)} TON\n{'Дата' if lang == 'ru' else 'Date'}: {tx.get('date', '')}"
                        )
                    )
                )
        else:
            caption = "У вас еще нет ни одной операции!" if lang == 'ru' else "You have no operations yet!"
            results.append(
                InlineQueryResultPhoto(
                    id=str(uuid.uuid4()),
                    photo_url=EMPTY_IMAGE,
                    thumb_url=EMPTY_IMAGE,
                    caption=caption
                )
            )
    
    # 5. SAVED_NFT_TOKEN - Избранные NFT
    elif 'saved_nft_token' in query:
        saved_nfts = user.get('saved_nft', [])
        
        if saved_nfts:
            for nft in saved_nfts:
                coll_label = "Коллекция" if lang == 'ru' else "Collection"
                results.append(
                    InlineQueryResultArticle(
                        id=str(uuid.uuid4()),
                        title=nft.get('name', 'Unnamed NFT'),
                        description=f"{coll_label}: {nft.get('collection', 'Unknown')}",
                        thumb_url=nft.get('image', EMPTY_IMAGE),
                        input_message_content=InputTextMessageContent(
                            f"{nft.get('name', 'Unnamed NFT')}\n{coll_label}: {nft.get('collection', 'Unknown')}"
                        )
                    )
                )
        else:
            caption = "Добавьте понравившийся NFT-токен в избранное!" if lang == 'ru' else "Add your favorite NFT token to favorites!"
            results.append(
                InlineQueryResultPhoto(
                    id=str(uuid.uuid4()),
                    photo_url=EMPTY_IMAGE,
                    thumb_url=EMPTY_IMAGE,
                    caption=caption
                )
            )
    
    # 6. NFT_COLLECTION - Список NFT коллекций
    elif 'nft_collection' in query:
        try:
            collections = db.get_nft_collections()
            
            if collections and len(collections) > 0:
                collections_list = list(collections.values())
                collections_list.sort(key=lambda x: x.get('volume', 0), reverse=True)
                
                volume_label = "Объём" if lang == 'ru' else "Volume"
                min_label = "Минимум" if lang == 'ru' else "Minimum"
                pcs_label = "шт" if lang == 'ru' else "pcs"
                
                for coll in collections_list[:50]:
                    volume = coll.get('volume', 0)
                    volume_str = f"{volume:,.0f}".replace(',', ' ') if volume >= 1000 else f"{volume:.2f}"
                    
                    min_price = coll.get('min_price', 0)
                    min_price_str = f"{min_price:.4f}" if min_price < 10 else f"{min_price:.2f}"
                    
                    desc = f"{volume_label}: {volume_str} {coll.get('currency','TON')} | {min_label}: {min_price_str} {coll.get('currency','TON')}"
                    
                    thumb = coll.get('image', '')
                    if not thumb or not thumb.startswith(('http://', 'https://')):
                        thumb = None
                    
                    result_params = {
                        'id': str(uuid.uuid4()),
                        'title': f"{coll.get('name', 'Unknown')} ({coll.get('count', 0)} {pcs_label})",
                        'description': desc,
                        'input_message_content': InputTextMessageContent(f"nft_collection_selected_{coll['id']}")
                    }
                    
                    if thumb:
                        result_params['thumb_url'] = thumb
                    
                    results.append(InlineQueryResultArticle(**result_params))
                
                # Фоновое обновление
                async def _update_collections_background():
                    try:
                        fresh_collections = await nft_api.get_all_nft_collections()
                        if fresh_collections:
                            collections_dict = {c['id']: c for c in fresh_collections}
                            db.save_nft_collections(collections_dict)
                    except Exception as e:
                        logger.error(f"Ошибка фонового обновления: {e}")
                
                asyncio.create_task(_update_collections_background())

        except Exception as e:
            logger.error(f"Ошибка загрузки NFT: {e}")
    
    # 7. PURCHASED_NFT - Купленные NFT токены
    elif 'purchased_nft' in query:
        purchased = user.get('nft_owned', [])
        
        if purchased:
            coll_label = "Коллекция" if lang == 'ru' else "Collection"
            date_label = "Дата" if lang == 'ru' else "Date"
            
            for nft in purchased[:10]:
                results.append(
                    InlineQueryResultArticle(
                        id=str(uuid.uuid4()),
                        title=nft.get('name', 'Unnamed NFT'),
                        description=f"{coll_label}: {nft.get('collection', 'Unknown')}",
                        input_message_content=InputTextMessageContent(
                            f"{nft.get('name', 'Unnamed NFT')}\n{coll_label}: {nft.get('collection', 'Unknown')}\n{date_label}: {nft.get('acquired_date', 'Unknown')}"
                        )
                    )
                )
        else:
            if lang == 'ru':
                caption = "Не найдено\n\nЗдесь будет список ваших NFT-токенов!"
            else:
                caption = "Not found\n\nHere will be a list of your NFT tokens!"
            
            results.append(
                InlineQueryResultPhoto(
                    id=str(uuid.uuid4()),
                    photo_url=EMPTY_IMAGE,
                    thumb_url=EMPTY_IMAGE,
                    caption=caption
                )
            )
    
    # 8. NFT_PERSONAL_COLLECTIONS - Персональные коллекции
    elif 'nft_personal_collections' in query:
        personal_collections = user.get('personal_nft_collections', [])
        
        blockchain_label = "Блокчейн" if lang == 'ru' else "Blockchain"
        create_label = "Создать персональную NFT-коллекцию" if lang == 'ru' else "Create personal NFT collection"
        create_desc = "Нажмите, чтобы создать свою коллекцию" if lang == 'ru' else "Click to create your collection"
        
        if personal_collections:
            for coll in personal_collections:
                results.append(
                    InlineQueryResultArticle(
                        id=str(uuid.uuid4()),
                        title=f"{coll.get('name', 'Unnamed')}",
                        description=f"{blockchain_label}: {coll.get('blockchain', 'TON')} | NFT: {coll.get('nft_count', 0)}",
                        input_message_content=InputTextMessageContent(f"personal_collection_selected_{coll['id']}")
                    )
                )
        
        results.append(
            InlineQueryResultArticle(
                id=str(uuid.uuid4()),
                title=create_label,
                description=create_desc,
                input_message_content=InputTextMessageContent("create_personal_nft_collection")
            )
        )
    
    # 9. DEFAULT - Главное меню inline
    else:
        crypto_label = "Криптовалюта (LIVE)" if lang == 'ru' else "Cryptocurrency (LIVE)"
        crypto_desc = "Актуальные курсы криптовалют" if lang == 'ru' else "Current cryptocurrency rates"
        crypto_content = "Используйте кнопку 'Выбрать криптовалюту'" if lang == 'ru' else "Use the 'Select cryptocurrency' button"
        
        results = [
            InlineQueryResultArticle(
                id=str(uuid.uuid4()),
                title=crypto_label,
                description=crypto_desc,
                input_message_content=InputTextMessageContent(crypto_content)
            )
        ]
    
    # Отправляем результаты
    cache_time = 0 if 'nft_collection' in query or 'nft_token' in query else 10
    
    try:
        await update.inline_query.answer(results, cache_time=cache_time)
    except Exception as e:
        logger.error(f"Ошибка отправки inline результатов: {e}")


class CombinedHandlers:
    """Объединенный класс обработчиков"""
    
    def __init__(self):
        self.menu = MenuHandler()
        self.finance = FinanceHandler()
        self.exchange = ExchangeHandler()
        self.nft = NFTHandler()
    
    async def start(self, update: Update, context):
        await self.menu.start(update, context)
    
    async def button_handler(self, update: Update, context):
        query = update.callback_query
        await query.answer()
        
        user = db.get_user(query.from_user.id)
        data = query.data
        
        # MENU
        if data == "main":
            await self.menu._show_main_menu(query)
        elif data == "cabinet":
            await self.menu._show_cabinet(query, user)
        
        # FINANCE
        elif data == "deposit":
            await self.finance._show_deposit_methods(query)
        elif data == "deposit_card":
            await self.finance._show_deposit_card(query)
            context.user_data['awaiting'] = 'deposit_amount'
        elif data == "deposit_crypto":
            await self.finance._show_deposit_crypto(query)
        elif data == "crypto_usdt":
            await self.finance._show_crypto_wallet(query, "USDT")
        elif data == "deposit_promo":
            await self.finance._show_deposit_promo(query)
            context.user_data['awaiting'] = 'promo_code'
        elif data == "withdraw":
            await self.finance._show_withdraw_methods(query)
        elif data == "withdraw_card":
            await self.finance._show_withdraw_card(query)
            context.user_data['awaiting'] = 'withdraw_card_details'
        elif data == "withdraw_sbp":
            await self.finance._show_withdraw_sbp(query)
            context.user_data['awaiting'] = 'withdraw_sbp_details'
        elif data == "withdraw_crypto":
            await self.finance._show_withdraw_crypto(query)
            context.user_data['awaiting'] = 'withdraw_crypto_details'
        
        # EXCHANGE
        elif data == "exchange":
            await self.exchange._show_exchange(query)
        elif data.startswith("buy_"):
            await self.exchange._show_buy_crypto(query, data.replace("buy_", ""))
        elif data.startswith("sell_"):
            await self.exchange._show_sell_crypto(query, data.replace("sell_", ""))
        elif data.startswith("swap_"):
            await self.exchange._show_swap_crypto(query, data.replace("swap_", ""))
        elif data.startswith("open_deal_"):
            await self.exchange._show_open_deal(query, data.replace("open_deal_", ""))
        
        # NFT MARKET
        elif data == "nft_market":
            await self.nft._show_nft_market(query)
        
        # NFT - Описание коллекции
        elif data.startswith("nft_desc_"):
            collection_id = data.replace("nft_desc_", "")
            await self.nft.show_nft_description(query, collection_id)
        
        # NFT - Возврат к коллекции
        elif data.startswith("nft_back_to_"):
            collection_id = data.replace("nft_back_to_", "")
            await self.nft.show_nft_collection_back(query, collection_id)
        
        # NFT - Покупка токена
        elif data.startswith("buy_nft_"):
            token_id = data.replace("buy_nft_", "")
            await self.nft.handle_buy_nft(query, token_id)
        
        # NFT - Добавление в избранное
        elif data.startswith("fav_nft_"):
            token_id = data.replace("fav_nft_", "")
            await self.nft.handle_favorite_nft(query, token_id)
        
        # NFT - Создание коллекции
        elif data == "create_nft_start":
            await self.nft.start_nft_collection_creation(query, context)
        elif data == "create_nft_ton":
            await self.nft.start_nft_collection_ton(query, context)
        elif data == "confirm_create_nft":
            await self.nft.confirm_nft_creation(query, context)
        elif data == "change_nft_logo":
            await self.nft.change_nft_logo(query, context)
        elif data == "finalize_create_nft":
            await self.nft.finalize_nft_creation(query, context)
        
        # SETTINGS
        elif data == "settings":
            await self.menu._show_settings(query)
        elif data == "settings_lang":
            await self.menu._show_language_select(query)
        elif data.startswith("lang_"):
            await self.menu._set_language(query, user, data.replace("lang_", ""))
        elif data == "settings_currency":
            await self.menu._show_currency_select(query)
        elif data.startswith("curr_"):
            await self.menu._set_currency(query, user, data.replace("curr_", ""))
        
        # INFO
        elif data == "info":
            await self.menu._show_info(query)
        elif data == "agreement":
            await self.menu._show_agreement(query)
        elif data == "news":
            await self.menu._show_news(query)
    
    async def message_handler(self, update: Update, context):
        text = update.message.text
        awaiting = context.user_data.get('awaiting')
        
        # CRYPTO - Выбор криптовалюты
        if text.startswith('crypto_selected_'):
            try:
                await update.message.delete()
            except:
                pass
            await self.exchange._send_crypto_details_with_buttons(update, context, text.replace('crypto_selected_', ''))
            return
        
        # NFT - Выбор коллекции
        if text.startswith('nft_collection_selected_'):
            try:
                await update.message.delete()
            except:
                pass
            await self.nft._send_nft_collection_details(update, context, text.replace('nft_collection_selected_', ''))
            return
        
        # NFT - Выбор конкретного токена
        if text.startswith('nft_token_selected_'):
            try:
                await update.message.delete()
            except:
                pass
            await self.nft._send_nft_token_details(update, context, text.replace('nft_token_selected_', ''))
            return
        
        # NFT - Создание персональной коллекции
        if text == 'create_personal_nft_collection':
            try:
                await update.message.delete()
            except:
                pass
            await self.nft.handle_personal_collection_creation(update, context)
            return
        
        # NFT - Процесс создания коллекции
        nft_creation = context.user_data.get('nft_creation', {})
        if nft_creation:
            step = nft_creation.get('step')
            if step == 'name':
                await self.nft.process_nft_creation_name(update, context, text)
                return
            elif step == 'description':
                await self.nft.process_nft_creation_description(update, context, text)
                return
        
        # FINANCE - Обработка ввода
        if awaiting == 'deposit_amount':
            await self.finance._process_deposit_amount(update, context, text)
        elif awaiting == 'promo_code':
            await self.finance._process_promo_code(update, context, text)
        elif awaiting == 'withdraw_card_details':
            await self.finance._process_withdraw_card(update, context, text)
        elif awaiting == 'withdraw_sbp_details':
            await self.finance._process_withdraw_sbp(update, context, text)
        elif awaiting == 'withdraw_crypto_details':
            await self.finance._process_withdraw_crypto(update, context, text)
    
    async def photo_handler(self, update: Update, context):
        nft_creation = context.user_data.get('nft_creation', {})
        
        # NFT - Загрузка логотипа коллекции
        if nft_creation and nft_creation.get('step') == 'logo':
            await self.nft.process_nft_creation_logo(update, context)
            return
        
        # FINANCE - Загрузка чека
        awaiting = context.user_data.get('awaiting')
        if awaiting == 'deposit_proof':
            await self.finance.photo_handler(update, context)


async def preload_nft_collections():
    try:
        logger.info("🔄 Предзагрузка NFT коллекций...")
        collections = await nft_api.get_all_nft_collections()
        
        if collections:
            logger.info(f"✅ Загружено {len(collections)} NFT коллекций")
            collections_dict = {c['id']: c for c in collections}
            db.save_nft_collections(collections_dict)

        logger.info("🖼️ Загрузка реальных изображений из TON блокчейна...")
        from shared.nft.ton_nft_fetcher import TONNFTFetcher
        from shared.nft.images import set_real_ton_images
        
        fetcher = TONNFTFetcher()
        real_images = await fetcher.get_real_nft_images(limit=200)
        
        if real_images:
            set_real_ton_images(real_images)
            logger.info(f"✅ Загружено {len(real_images)} реальных изображений NFT")
        else:
            logger.warning("⚠️ Не удалось загрузить реальные изображения, используем резервные")
        
        await fetcher.close()

    except Exception as e:
        logger.error(f"Ошибка предзагрузки NFT: {e}")


def main():
    try:
        logger.info("Начало запуска клиентского бота...")
        
        if not CLIENT_BOT_TOKEN:
            logger.error("CLIENT_BOT_TOKEN не установлен!")
            sys.exit(1)
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        application = Application.builder().token(CLIENT_BOT_TOKEN).build()
        handlers = CombinedHandlers()
        
        application.add_handler(CommandHandler("start", handlers.start))
        application.add_handler(CallbackQueryHandler(handlers.button_handler))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.message_handler))
        application.add_handler(MessageHandler(filters.PHOTO, handlers.photo_handler))
        application.add_handler(InlineQueryHandler(inline_query_handler))
        
        logger.info("=" * 50)
        logger.info("⏳ Предзагрузка данных...")
        loop.run_until_complete(preload_nft_collections())
        logger.info("=" * 50)
        logger.info("🚀 Клиентский бот запущен и готов к работе!")
        logger.info("=" * 50)
        
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)
    finally:
        try:
            if loop and not loop.is_closed():
                try:
                    loop.run_until_complete(crypto_api.close())
                except:
                    pass
                try:
                    loop.run_until_complete(nft_api.close())
                except:
                    pass
                loop.close()
        except:
            pass


if __name__ == '__main__':
    main()