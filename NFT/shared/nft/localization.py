# shared/nft/localization.py - ЛОКАЛИЗАЦИЯ ДЛЯ NFT

import random


def get_rarity_localized(rarity: str, lang: str = 'ru') -> str:
    """Получить локализованное название редкости"""
    rarity_translations = {
        'ru': {
            'Common': 'Обычный',
            'Uncommon': 'Необычный',
            'Rare': 'Редкий',
            'Epic': 'Эпический',
            'Legendary': 'Легендарный',
            'Mythic': 'Мифический'
        },
        'en': {
            'Common': 'Common',
            'Uncommon': 'Uncommon',
            'Rare': 'Rare',
            'Epic': 'Epic',
            'Legendary': 'Legendary',
            'Mythic': 'Mythic'
        }
    }
    return rarity_translations.get(lang, rarity_translations['ru']).get(rarity, rarity)


def get_token_description_localized(token_num: int, collection_name: str, lang: str = 'ru') -> str:
    """Получить локализованное описание токена"""
    descriptions_ru = [
        f'Уникальный NFT токен #{token_num} из коллекции {collection_name} с редкими характеристиками и особыми атрибутами.',
        f'Коллекционный предмет #{token_num} высокого качества из премиум коллекции {collection_name}.',
        f'Эксклюзивный токен #{token_num} с уникальными чертами и дизайном из {collection_name}.',
        f'Редкий NFT #{token_num} с особыми свойствами и характеристиками.',
        f'Ценный коллекционный предмет #{token_num} для истинных ценителей.',
        f'Токен #{token_num} с уникальной комбинацией атрибутов из коллекции {collection_name}.',
        f'Премиум NFT #{token_num} из ограниченной серии {collection_name}.',
        f'Особенный токен #{token_num} с эксклюзивными чертами.',
        f'Уникальный дизайн и редкие характеристики токена #{token_num}.',
        f'Коллекционный NFT #{token_num} высшего качества из {collection_name}.',
    ]
    
    descriptions_en = [
        f'Unique NFT token #{token_num} from the {collection_name} collection with rare characteristics and special attributes.',
        f'High-quality collectible #{token_num} from premium {collection_name} collection.',
        f'Exclusive token #{token_num} with unique features and design from {collection_name}.',
        f'Rare NFT #{token_num} with special properties and characteristics.',
        f'Valuable collectible #{token_num} for true connoisseurs.',
        f'Token #{token_num} with unique attribute combination from {collection_name} collection.',
        f'Premium NFT #{token_num} from limited {collection_name} series.',
        f'Special token #{token_num} with exclusive features.',
        f'Unique design and rare characteristics of token #{token_num}.',
        f'Premium quality collectible NFT #{token_num} from {collection_name}.',
    ]
    
    descriptions = descriptions_ru if lang == 'ru' else descriptions_en
    return random.choice(descriptions)


def get_attributes_localized(rarity: str, lang: str = 'ru'):
    """Генерация атрибутов для NFT токена с локализацией"""
    attributes = []
    
    attr_counts = {
        'Common': 3,
        'Uncommon': 4,
        'Rare': 5,
        'Epic': 6,
        'Legendary': 7,
        'Mythic': 8
    }
    
    if lang == 'ru':
        attr_types = [
            ('Фон', ['Синий', 'Зелёный', 'Красный', 'Фиолетовый', 'Оранжевый', 'Розовый']),
            ('Глаза', ['Лазерные', 'Обычные', 'Закрытые', 'Подмигивающие', 'Гипнотические']),
            ('Одежда', ['Худи', 'Костюм', 'Футболка', 'Куртка', 'Броня']),
            ('Аксессуар', ['Шляпа', 'Очки', 'Серьга', 'Ожерелье', 'Корона']),
            ('Рот', ['Улыбка', 'Хмурый', 'Нейтральный', 'Язык', 'Удивлённый']),
            ('Волосы', ['Короткие', 'Длинные', 'Лысый', 'Ирокез', 'Кудрявые']),
            ('Особое', ['Свечение', 'Тень', 'Аура', 'Крылья', 'Нимб']),
            ('Узор', ['Однотонный', 'Полосатый', 'В точку', 'Галактика', 'Радуга'])
        ]
    else:
        attr_types = [
            ('Background', ['Blue', 'Green', 'Red', 'Purple', 'Orange', 'Pink']),
            ('Eyes', ['Laser', 'Normal', 'Closed', 'Wink', 'Hypnotized']),
            ('Clothing', ['Hoodie', 'Suit', 'T-Shirt', 'Jacket', 'Armor']),
            ('Accessory', ['Hat', 'Glasses', 'Earring', 'Necklace', 'Crown']),
            ('Mouth', ['Smile', 'Frown', 'Neutral', 'Tongue', 'Surprised']),
            ('Hair', ['Short', 'Long', 'Bald', 'Mohawk', 'Curly']),
            ('Special', ['Glow', 'Shadow', 'Aura', 'Wings', 'Halo']),
            ('Pattern', ['Solid', 'Striped', 'Dotted', 'Galaxy', 'Rainbow'])
        ]
    
    count = attr_counts.get(rarity, 3)
    selected_types = random.sample(attr_types, min(count, len(attr_types)))
    
    for trait_type, values in selected_types:
        attributes.append({
            'trait_type': trait_type,
            'value': random.choice(values)
        })
    
    return attributes