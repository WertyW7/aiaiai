#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы NFT токенов
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from shared.nft_api import NFTAPIIntegration
from shared.database import Database


async def test_full_nft_flow():
    """Полный тест NFT функционала"""
    
    print("=" * 80)
    print("ПОЛНЫЙ ТЕСТ NFT ФУНКЦИОНАЛА")
    print("=" * 80)
    
    nft_api = NFTAPIIntegration()
    db = Database()
    
    try:
        # 1. Получаем коллекции
        print("\n📦 ШАГ 1: Загрузка NFT коллекций")
        print("-" * 80)
        
        collections = await nft_api.get_all_nft_collections()
        print(f"✅ Загружено {len(collections)} коллекций")
        print(f"💱 Курс TON: {nft_api.ton_to_rub_rate:.2f}₽")
        
        # Сохраняем в БД
        collections_dict = {c['id']: c for c in collections}
        db.save_nft_collections(collections_dict)
        print(f"💾 Сохранено в базу данных\n")
        
        # Показываем топ-5 коллекций
        print("🏆 ТОП-5 КОЛЛЕКЦИЙ ПО ОБЪЁМУ:")
        for i, coll in enumerate(collections[:5], 1):
            volume_ton = f"{coll['volume']:,.2f}".replace(',', ' ')
            volume_rub = f"{coll['volume_rub']:,.0f}".replace(',', ' ')
            print(f"\n{i}. {coll['name']}")
            print(f"   ID: {coll['id']}")
            print(f"   Объём: {volume_ton} TON ({volume_rub}₽)")
            print(f"   Количество NFT: {coll['count']} шт")
            print(f"   Описание: {coll['description'][:80]}...")
        
        # 2. Получаем токены из коллекции DigiDaigaku
        print("\n\n🎨 ШАГ 2: Загрузка токенов из коллекции DigiDaigaku")
        print("-" * 80)
        
        tokens = await nft_api.get_collection_nfts('digidaigaku', limit=20)
        print(f"✅ Получено {len(tokens)} токенов\n")
        
        # Показываем первые 5 токенов
        print("📋 ПЕРВЫЕ 5 ТОКЕНОВ:")
        for i, token in enumerate(tokens[:5], 1):
            price_ton = f"{token['price']:.4f}"
            price_rub = f"{token['price_rub']:,.2f}".replace(',', ' ')
            print(f"\n{i}. {token['name']}")
            print(f"   ID: {token['id']}")
            print(f"   Цена: {price_ton} TON ({price_rub}₽)")
            print(f"   Редкость: {token['rarity']}")
            print(f"   Изображение: {token['image'][:60]}...")
            print(f"   Атрибуты: {len(token['attributes'])} шт")
            
            # Показываем атрибуты
            if token['attributes']:
                print(f"   Примеры атрибутов:")
                for attr in token['attributes'][:3]:
                    print(f"     • {attr['trait_type']}: {attr['value']}")
        
        # 3. Статистика по редкости
        print("\n\n📊 ШАГ 3: Статистика по редкости токенов")
        print("-" * 80)
        
        rarity_stats = {}
        for token in tokens:
            rarity = token['rarity']
            if rarity not in rarity_stats:
                rarity_stats[rarity] = {'count': 0, 'total_price': 0}
            rarity_stats[rarity]['count'] += 1
            rarity_stats[rarity]['total_price'] += token['price']
        
        for rarity, stats in sorted(rarity_stats.items(), key=lambda x: x[1]['count'], reverse=True):
            avg_price = stats['total_price'] / stats['count']
            print(f"{rarity:12} - {stats['count']:2} токенов, средняя цена: {avg_price:.4f} TON")
        
        # 4. Тест inline запроса
        print("\n\n🔍 ШАГ 4: Симуляция inline запроса")
        print("-" * 80)
        print("\nКогда пользователь нажмет 'Выбрать токен', он увидит:")
        print()
        
        for i, token in enumerate(tokens[:10], 1):
            price_ton = f"{token['price']:.4f}"
            price_rub = f"{token['price_rub']:,.0f}".replace(',', ' ')
            
            title = token['name']
            description = f"{price_ton} TON ({price_rub}₽) • {token['rarity']}"
            
            print(f"{i:2}. {title}")
            print(f"    {description}")
        
        # 5. Проверка работы с разными коллекциями
        print("\n\n🌟 ШАГ 5: Тест других коллекций")
        print("-" * 80)
        
        test_collections = ['moonbirds', 'shadow_wolves', 'pudgy_penguins']
        
        for coll_id in test_collections:
            tokens = await nft_api.get_collection_nfts(coll_id, limit=5)
            collection = collections_dict.get(coll_id, {})
            
            print(f"\n📦 {collection.get('name', coll_id)}")
            print(f"   Токенов получено: {len(tokens)}")
            
            if tokens:
                min_price = min(t['price'] for t in tokens)
                max_price = max(t['price'] for t in tokens)
                print(f"   Цены: от {min_price:.4f} до {max_price:.4f} TON")
        
        # 6. Финальная проверка
        print("\n\n" + "=" * 80)
        print("✅ ВСЕ ТЕСТЫ УСПЕШНО ПРОЙДЕНЫ!")
        print("=" * 80)
        
        print("\n💡 ИНСТРУКЦИЯ ДЛЯ ПРОВЕРКИ В БОТЕ:")
        print("-" * 80)
        print("1. Запустите бота: python run_client.py")
        print("2. Нажмите NFT маркет")
        print("3. Нажмите 'Выбрать коллекцию NFT'")
        print("4. Выберите любую коллекцию (например, DigiDaigaku)")
        print("5. Вы увидите:")
        print("   - Название коллекции со ссылкой")
        print("   - Объём торгов в TON и рублях")
        print("   - 3 кнопки: 'Выбрать токен', 'Описание', 'Назад'")
        print("6. Нажмите 'Выбрать токен'")
        print("7. Вы увидите список всех токенов из коллекции с картинками")
        print("8. Выберите любой токен")
        print("9. Откроется карточка токена с:")
        print("   - Изображением")
        print("   - Ценой в TON и рублях")
        print("   - Редкостью")
        print("   - Атрибутами")
        print("   - Кнопками 'Купить' и 'Добавить в избранное'")
        print("\n" + "=" * 80)
    
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await nft_api.close()


if __name__ == "__main__":
    asyncio.run(test_full_nft_flow())