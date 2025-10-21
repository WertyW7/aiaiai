# shared/crypto_api.py - ПОЛНЫЙ КОРРЕКТНЫЙ ФАЙЛ

import aiohttp
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class CryptoAPIIntegration:
    """Интеграция с CoinGecko API для получения актуальных курсов"""
    
    def __init__(self):
        self.base_url = "https://api.coingecko.com/api/v3"
        self.session = None
        # ОБНОВЛЕННЫЕ ЛОГОТИПЫ
        self.crypto_logos = {
            'BTC': 'https://cryptologos.cc/logos/bitcoin-btc-logo.png',
            'ETH': 'https://cryptologos.cc/logos/ethereum-eth-logo.png',
            'LTC': 'https://cryptologos.cc/logos/litecoin-ltc-logo.png',
            'TON': 'https://cryptologos.cc/logos/toncoin-ton-logo.png',
            'MATIC': 'https://cryptologos.cc/logos/polygon-matic-logo.png',
            'ADA': 'https://i.postimg.cc/fTw8xWyn/3305878.png',
            'QTUM': 'https://cryptologos.cc/logos/qtum-qtum-logo.png',
            'SOL': 'https://cryptologos.cc/logos/solana-sol-logo.png',
            'TRX': 'https://i.postimg.cc/FFqjK9Sc/trx-2ynri4p1kxp5a8djpqdzy8.png',
            'NEAR': 'https://i.postimg.cc/tCXBhRTM/14446201.png',
            'DOGE': 'https://cryptologos.cc/logos/dogecoin-doge-logo.png',
            'XRP': 'https://i.postimg.cc/659Md6q9/xrp-logo.png',
            'BNB': 'https://cryptologos.cc/logos/bnb-bnb-logo.png',
        }
    
    async def _get_session(self):
        """Получение или создание aiohttp сессии"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close(self):
        """Закрытие сессии"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    def get_crypto_logo(self, symbol: str) -> str:
        """Получить URL логотипа криптовалюты"""
        return self.crypto_logos.get(symbol, 'https://via.placeholder.com/64x64.png?text=' + symbol)
    
    async def get_crypto_prices(self) -> Dict[str, Dict]:
        """
        Получить актуальные курсы криптовалют
        """
        try:
            session = await self._get_session()
            
            url = f"{self.base_url}/simple/price"
            params = {
                'ids': 'bitcoin,ethereum,litecoin,the-open-network,matic-network,cardano,qtum,solana,tron,near,dogecoin,ripple,binancecoin',
                'vs_currencies': 'rub,usd',
                'include_24hr_change': 'true'
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_crypto_data(data)
                else:
                    logger.error(f"Ошибка получения курсов: {response.status}")
                    return self._get_fallback_prices()
        
        except Exception as e:
            logger.error(f"Ошибка при запросе к CoinGecko API: {e}")
            return self._get_fallback_prices()
    
    def _parse_crypto_data(self, data: Dict) -> Dict[str, Dict]:
        """Парсинг данных от CoinGecko"""
        result = {}
        
        crypto_mapping = {
            'bitcoin': ('BTC', 'Bitcoin'),
            'ethereum': ('ETH', 'Ethereum'),
            'litecoin': ('LTC', 'Litecoin'),
            'the-open-network': ('TON', 'Toncoin'),
            'matic-network': ('MATIC', 'Polygon'),
            'cardano': ('ADA', 'Cardano'),
            'qtum': ('QTUM', 'Qtum'),
            'solana': ('SOL', 'Solana'),
            'tron': ('TRX', 'TRON'),
            'near': ('NEAR', 'NEAR'),
            'dogecoin': ('DOGE', 'Dogecoin'),
            'ripple': ('XRP', 'Ripple'),
            'binancecoin': ('BNB', 'Binance coin'),
        }
        
        for coin_id, (symbol, name) in crypto_mapping.items():
            if coin_id in data:
                result[symbol] = {
                    'name': name,
                    'symbol': symbol,
                    'price_rub': data[coin_id].get('rub', 0),
                    'price_usd': data[coin_id].get('usd', 0),
                    'change_24h': data[coin_id].get('rub_24h_change', 0),
                    'logo': self.get_crypto_logo(symbol)
                }
        
        return result
    
    def _get_fallback_prices(self) -> Dict[str, Dict]:
        """Резервные цены если API недоступен"""
        fallback = {
            'BTC': {'name': 'Bitcoin', 'symbol': 'BTC', 'price_rub': 9103708.01, 'price_usd': 110718, 'change_24h': 0},
            'ETH': {'name': 'Ethereum', 'symbol': 'ETH', 'price_rub': 329363.52, 'price_usd': 4019, 'change_24h': 0},
            'LTC': {'name': 'Litecoin', 'symbol': 'LTC', 'price_rub': 7567.50, 'price_usd': 94, 'change_24h': 0},
            'TON': {'name': 'Toncoin', 'symbol': 'TON', 'price_rub': 184.70, 'price_usd': 2.26, 'change_24h': 0},
            'MATIC': {'name': 'Polygon', 'symbol': 'MATIC', 'price_rub': 16.06, 'price_usd': 0.19, 'change_24h': 0},
            'ADA': {'name': 'Cardano', 'symbol': 'ADA', 'price_rub': 55.13, 'price_usd': 0.67, 'change_24h': 0},
            'QTUM': {'name': 'Qtum', 'symbol': 'QTUM', 'price_rub': 161.84, 'price_usd': 1.97, 'change_24h': 0},
            'SOL': {'name': 'Solana', 'symbol': 'SOL', 'price_rub': 15853.20, 'price_usd': 193, 'change_24h': 0},
            'TRX': {'name': 'TRON', 'symbol': 'TRX', 'price_rub': 26.63, 'price_usd': 0.32, 'change_24h': 0},
            'NEAR': {'name': 'NEAR', 'symbol': 'NEAR', 'price_rub': 192.43, 'price_usd': 2.34, 'change_24h': 0},
            'DOGE': {'name': 'Dogecoin', 'symbol': 'DOGE', 'price_rub': 16.19, 'price_usd': 0.19, 'change_24h': 0},
            'XRP': {'name': 'Ripple', 'symbol': 'XRP', 'price_rub': 204.78, 'price_usd': 2.49, 'change_24h': 0},
            'BNB': {'name': 'Binance coin', 'symbol': 'BNB', 'price_rub': 90682.28, 'price_usd': 1104, 'change_24h': 0},
        }
        
        for symbol in fallback:
            fallback[symbol]['logo'] = self.get_crypto_logo(symbol)
        
        return fallback
    
    def format_price(self, price: float) -> str:
        """Форматирование цены с разделителями"""
        if price == 0:
            return "Недоступно"
        return f"{price:,.2f}".replace(',', ' ')
    
    def format_change(self, change: float) -> str:
        """Форматирование изменения за 24ч"""
        if change > 0:
            return f"📈 +{change:.2f}%"
        elif change < 0:
            return f"📉 {change:.2f}%"
        else:
            return "0%"


async def test_crypto_api():
    """Тест получения курсов"""
    api = CryptoAPIIntegration()
    
    try:
        prices = await api.get_crypto_prices()
        
        print("Актуальные курсы криптовалют:\n")
        for symbol, data in prices.items():
            print(f"{data['name']} ({symbol})")
            print(f"  Цена: {api.format_price(data['price_rub'])} ₽")
            print(f"  USD: ${api.format_price(data['price_usd'])}")
            print(f"  24ч: {api.format_change(data['change_24h'])}")
            print(f"  Логотип: {data['logo']}")
            print()
    
    finally:
        await api.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_crypto_api())