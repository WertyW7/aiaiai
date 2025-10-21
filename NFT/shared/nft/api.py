import random
import aiohttp
import logging

from .images import get_token_image
from .ton_nft_fetcher import TONNFTFetcher
from .collections import NFT_COLLECTIONS
from ..utils import get_token_description_localized, get_rarity_localized, get_attributes_localized

logger = logging.getLogger(__name__)


class NFTAPIIntegration:
    """Интеграция с NFT API (TON + локальные коллекции)"""

    def __init__(self):
        self.session = aiohttp.ClientSession()
        self.ton_fetcher = TONNFTFetcher(self.session)
        self.ton_to_rub_rate = 180.0

    async def close(self):
        await self.session.close()

    async def get_all_nft_collections(self):
        """Получить все коллекции"""
        collections = []

        for coll in NFT_COLLECTIONS:
            collections.append({
                'id': coll['id'],
                'name': coll['name'],
                'count': coll['count'],
                'volume': coll['volume'],
                'volume_rub': coll['volume'] * self.ton_to_rub_rate,
                'description': coll['description'],
                'image': coll['image']
            })

        return collections

    def ton_to_rub(self, ton_amount: float) -> float:
        """Перевод TON → RUB"""
        return ton_amount * self.ton_to_rub_rate

    async def get_collection_nfts(self, collection_id: str, limit: int = 50, lang: str = 'ru'):
        """
        Получить список NFT из коллекции.
        """
        logger.info(f"📦 Запрос токенов коллекции: {collection_id}")

        # Заглушка данных коллекции
        collection = next((c for c in NFT_COLLECTIONS if c['id'] == collection_id), None)
        if not collection:
            logger.error(f"❌ Коллекция не найдена: {collection_id}")
            return []

        collection_name = collection['name']
        base_price = collection['volume'] / max(collection['count'], 1)
        token_type = collection.get('token_type', 'NFT')

        rarities = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary']
        rarity_weights = [0.5, 0.25, 0.15, 0.07, 0.03]
        rarity_multipliers = {
            'Common': 1.0,
            'Uncommon': 1.2,
            'Rare': 1.6,
            'Epic': 2.3,
            'Legendary': 3.8,
        }

        tokens = []

        # Генерация тестовых токенов
        for i in range(1, min(limit, 100) + 1):
            rarity = random.choices(rarities, weights=rarity_weights)[0]
            price_multiplier = rarity_multipliers.get(rarity, 1.0)
            price_ton = self._calculate_dynamic_price(
                base_price * price_multiplier,
                volatility=0.15
            )

            # РЕАЛЬНОЕ изображение токена
            image_url = get_token_image(collection_id, i)

            token = {
                'id': f"{collection_id}_{i}",
                'collection_id': collection_id,
                'name': f"{collection_name} #{i}",
                'image': image_url,
                'price': round(price_ton, 4),
                'price_rub': round(self.ton_to_rub(price_ton), 2),
                'currency': 'TON',
                'description': get_token_description_localized(i, collection_name, lang),
                'rarity': rarity,
                'rarity_localized': get_rarity_localized(rarity, lang),
                'token_type': token_type,
                'owner': 'EQ' + ''.join(random.choices('0123456789ABCDEFabcdef', k=46)),
                'attributes': get_attributes_localized(i, lang)
            }

            tokens.append(token)

        # Сортировка по цене
        tokens.sort(key=lambda x: x['price'])
        return tokens

    def _calculate_dynamic_price(self, base_price: float, volatility: float = 0.1) -> float:
        """Добавляем случайную волатильность к цене"""
        change = random.uniform(-volatility, volatility)
        return max(base_price * (1 + change), 0.01)


# === Тестовый запуск ===
async def test_nft_api():
    """Тест NFT API"""
    api = NFTAPIIntegration()

    try:
        print("=" * 70)
        print("ТЕСТ NFT API С РЕАЛЬНЫМИ ИЗОБРАЖЕНИЯМИ ИЗ TON")
        print("=" * 70)

        collections = await api.get_all_nft_collections()
        print(f"✅ Загружено {len(collections)} коллекций")

        tokens = await api.get_collection_nfts('digidaigaku', limit=5)
        print(f"✅ Получено {len(tokens)} токенов из digidaigaku")

        for t in tokens[:3]:
            print(f"- {t['name']} | {t['price']} TON | {t['image']}")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

    finally:
        await api.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_nft_api())
