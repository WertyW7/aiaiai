import random

# Кэш реальных TON-изображений (если есть)
_REAL_TON_IMAGES_CACHE = []


def get_token_image(collection_id: str, token_index: int) -> str:
    """Получить изображение токена: сначала реальные TON, потом маппинг коллекции, иначе плейсхолдер."""
    # 1) реальные TON картинки из кэша
    if _REAL_TON_IMAGES_CACHE and len(_REAL_TON_IMAGES_CACHE) > 0:
        return _REAL_TON_IMAGES_CACHE[token_index % len(_REAL_TON_IMAGES_CACHE)]

    # 2) предзаданный маппинг картинок по коллекциям
    COLLECTION_TOKEN_IMAGES = {
        'digidaigaku': [
            'https://i.postimg.cc/2SVq9S2K/digidaigaku-1.png',
            'https://i.postimg.cc/HxBFJZx3/digidaigaku-2.png',
            'https://i.postimg.cc/N0rjzNQJ/digidaigaku-3.png',
        ],
        'moonbirds': [
            'https://i.postimg.cc/VLJf8Qx0/moonbirds-1.png',
            'https://i.postimg.cc/nz7QqT0c/moonbirds-2.png',
            'https://i.postimg.cc/5yTSTJbZ/moonbirds-3.png',
        ],
        'shadow_wolves': [
            'https://i.postimg.cc/8CkWxh2y/shadowwolves-1.png',
            'https://i.postimg.cc/7Zk7nhDk/shadowwolves-2.png',
            'https://i.postimg.cc/tJc4m24X/shadowwolves-3.png',
        ],
        'pudgy_penguins': [
            'https://i.postimg.cc/B6bvhp4B/pudgy-1.png',
            'https://i.postimg.cc/02zPH1mx/pudgy-2.png',
            'https://i.postimg.cc/RZctgk6g/pudgy-3.png',
        ],
        'lil_pudgys': [
            'https://i.postimg.cc/g0K7mK28/lilpudgys-1.png',
            'https://i.postimg.cc/3r8s6hW1/lilpudgys-2.png',
            'https://i.postimg.cc/VvPnYQhY/lilpudgys-3.png',
        ],
        'the_bears': [
            'https://i.postimg.cc/4yG7R5vV/bear-1.png',
            'https://i.postimg.cc/K8g3mPtJ/bear-2.png',
            'https://i.postimg.cc/2SvVVbZf/bear-3.png',
        ],
        'meebits': [
            'https://i.postimg.cc/bwRqJsxN/meebit-1.png',
            'https://i.postimg.cc/7YMzQnXh/meebit-2.png',
        ],
        'wrapped_cryptopunks': [
            'https://i.postimg.cc/d19zFCdy/resolve.webp',
            'https://i.postimg.cc/RhKRWZ5P/punk-1.png',
            'https://i.postimg.cc/Wb7j3QKy/punk-2.png',
        ],
    }

    if collection_id in COLLECTION_TOKEN_IMAGES:
        images = COLLECTION_TOKEN_IMAGES[collection_id]
        return images[token_index % len(images)]

    # 3) плейсхолдер, если нет ничего
    return 'https://via.placeholder.com/400/4A90E2/FFFFFF?text=NFT'
