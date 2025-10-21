# shared/nft/ton_nft_fetcher.py - ПОЛУЧЕНИЕ РЕАЛЬНЫХ NFT ИЗ TON БЛОКЧЕЙНА

import aiohttp
import logging
from typing import List, Dict, Optional
import asyncio

logger = logging.getLogger(__name__)


class TONNFTFetcher:
    """Класс для получения реальных NFT из блокчейна TON"""
    
    def __init__(self):
        self.base_url = "https://tonapi.io/v2"
        self.session = None
        
        # РЕАЛЬНЫЕ АДРЕСА NFT КОЛЛЕКЦИЙ В TON БЛОКЧЕЙНЕ
        # Используем Fragment Numbers для ВСЕХ коллекций как источник реальных изображений
        self.fragment_address = 'EQAOQdwdw8kGftJCSFgOErM1mBjYPe4DBPq8-AhF6vr9si5N'
    
    async def _get_session(self):
        """Получение или создание aiohttp сессии"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close(self):
        """Закрытие сессии"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def get_real_nft_images(self, limit: int = 100) -> List[str]:
        """
        Получить список РЕАЛЬНЫХ изображений NFT из блокчейна TON
        
        Returns:
            Список URL реальных изображений
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/nfts/collections/{self.fragment_address}/items"
            params = {
                'limit': min(limit, 1000),
                'offset': 0
            }
            
            logger.info(f"🔍 Загрузка реальных изображений NFT из TON...")
            
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    nft_items = data.get('nft_items', [])
                    
                    images = []
                    for item in nft_items:
                        metadata = item.get('metadata', {})
                        image_url = metadata.get('image', '')
                        
                        # Конвертируем IPFS в HTTP
                        if image_url.startswith('ipfs://'):
                            image_url = image_url.replace('ipfs://', 'https://ipfs.io/ipfs/')
                        
                        if image_url:
                            images.append(image_url)
                    
                    logger.info(f"✅ Загружено {len(images)} реальных изображений")
                    return images
                else:
                    logger.error(f"❌ Ошибка API: статус {response.status}")
                    return []
        
        except asyncio.TimeoutError:
            logger.error(f"⏱️ Таймаут при запросе")
            return []
        except Exception as e:
            logger.error(f"❌ Ошибка получения изображений: {e}")
            return []


# Тест
async def test_ton_nft_fetcher():
    """Тест получения реальных изображений"""
    fetcher = TONNFTFetcher()
    
    try:
        print("=" * 70)
        print("ТЕСТ ПОЛУЧЕНИЯ РЕАЛЬНЫХ ИЗОБРАЖЕНИЙ ИЗ TON")
        print("=" * 70)
        
        images = await fetcher.get_real_nft_images(limit=10)
        
        if images:
            print(f"\n✅ Получено {len(images)} реальных изображений:\n")
            for i, img in enumerate(images[:5], 1):
                print(f"{i}. {img}")
        else:
            print("❌ Не удалось загрузить изображения")
        
        print("\n" + "=" * 70)
    
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await fetcher.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_ton_nft_fetcher())