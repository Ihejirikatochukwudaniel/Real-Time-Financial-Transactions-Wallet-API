"""
Currency utilities for multi-currency support
"""
from models.wallet import Currency


EXCHANGE_RATES = {
    (Currency.USD, Currency.EUR): 0.92,
    (Currency.USD, Currency.GBP): 0.79,
    (Currency.USD, Currency.JPY): 149.50,
    (Currency.USD, Currency.AUD): 1.53,
    (Currency.USD, Currency.CAD): 1.36,
    (Currency.USD, Currency.CHF): 0.88,
    (Currency.USD, Currency.CNY): 7.24,
    # Reverse rates
    (Currency.EUR, Currency.USD): 1.09,
    (Currency.GBP, Currency.USD): 1.27,
    (Currency.JPY, Currency.USD): 0.0067,
    (Currency.AUD, Currency.USD): 0.65,
    (Currency.CAD, Currency.USD): 0.74,
    (Currency.CHF, Currency.USD): 1.14,
    (Currency.CNY, Currency.USD): 0.14,
}


def get_exchange_rate(from_currency: Currency, to_currency: Currency) -> float:
    """Get exchange rate between two currencies"""
    if from_currency == to_currency:
        return 1.0
    
    rate = EXCHANGE_RATES.get((from_currency, to_currency))
    if rate is None:
        raise ValueError(f"No exchange rate available for {from_currency} to {to_currency}")
    
    return rate


def convert_currency(amount: float, from_currency: Currency, to_currency: Currency) -> float:
    """Convert amount from one currency to another"""
    rate = get_exchange_rate(from_currency, to_currency)
    return round(amount * rate, 2)


def get_supported_currencies() -> list[str]:
    """Get list of supported currencies"""
    return [c.value for c in Currency]
