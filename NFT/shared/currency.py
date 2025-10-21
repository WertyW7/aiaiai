# shared/currency.py - Конвертер валют

class CurrencyConverter:
    """Конвертер валют с актуальными курсами"""
    
    # Курсы относительно RUB (обновляются вручную)
    RATES = {
        'RUB': 1.0,
        'USD': 0.0108,  # 1 RUB = 0.0108 USD (примерно 92 руб за доллар)
        'EUR': 0.0099,  # 1 RUB = 0.0099 EUR (примерно 101 руб за евро)
        'KZT': 4.93,    # 1 RUB = 4.93 KZT (примерно 0.20 руб за тенге)
        'UAH': 0.40,    # 1 RUB = 0.40 UAH (примерно 2.5 руб за гривну)
    }
    
    # Символы валют
    SYMBOLS = {
        'RUB': '₽',
        'USD': '$',
        'EUR': '€',
        'KZT': '₸',
        'UAH': '₴',
    }
    
    @classmethod
    def convert(cls, amount: float, from_currency: str, to_currency: str) -> float:
        """
        Конвертировать сумму из одной валюты в другую
        
        Args:
            amount: Сумма для конвертации
            from_currency: Исходная валюта (RUB, USD, EUR, KZT, UAH)
            to_currency: Целевая валюта
        
        Returns:
            Сконвертированная сумма
        """
        if from_currency == to_currency:
            return amount
        
        # Конвертируем в RUB, затем в целевую валюту
        amount_in_rub = amount / cls.RATES.get(from_currency, 1.0)
        result = amount_in_rub * cls.RATES.get(to_currency, 1.0)
        
        return round(result, 2)
    
    @classmethod
    def get_symbol(cls, currency: str) -> str:
        """Получить символ валюты"""
        return cls.SYMBOLS.get(currency, currency)
    
    @classmethod
    def format_amount(cls, amount: float, currency: str) -> str:
        """Форматировать сумму с символом валюты"""
        symbol = cls.get_symbol(currency)
        
        # Форматируем число с разделителями тысяч
        if amount >= 1000:
            formatted = f"{amount:,.2f}".replace(',', ' ')
        else:
            formatted = f"{amount:.2f}"
        
        # Для RUB, UAH, KZT символ после числа
        if currency in ['RUB', 'UAH', 'KZT']:
            return f"{formatted}{symbol}"
        else:  # USD, EUR - символ перед числом
            return f"{symbol}{formatted}"


# Пример использования
if __name__ == "__main__":
    converter = CurrencyConverter()
    
    print("Примеры конвертации:")
    print(f"1000 RUB = {converter.format_amount(converter.convert(1000, 'RUB', 'USD'), 'USD')}")
    print(f"1000 RUB = {converter.format_amount(converter.convert(1000, 'RUB', 'EUR'), 'EUR')}")
    print(f"1000 RUB = {converter.format_amount(converter.convert(1000, 'RUB', 'KZT'), 'KZT')}")
    print(f"1000 RUB = {converter.format_amount(converter.convert(1000, 'RUB', 'UAH'), 'UAH')}")
    print()
    print(f"100 USD = {converter.format_amount(converter.convert(100, 'USD', 'RUB'), 'RUB')}")
    print(f"100 EUR = {converter.format_amount(converter.convert(100, 'EUR', 'RUB'), 'RUB')}")