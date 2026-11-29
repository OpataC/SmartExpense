import logging
import requests
from decimal import Decimal
from .models import ExchangeRate

logger = logging.getLogger(__name__)

# Safety defaults only used if a currency has never been fetched online before
INITIAL_SAFETY_RATES = {
    "USD": Decimal("1.000000"),
    "KES": Decimal("0.007750"),
    "EUR": Decimal("1.080000"),
    "GBP": Decimal("1.270000"),
    "UGX": Decimal("0.000270"),
    "TZS": Decimal("0.000380"),
}


def convert_to_usd(amount, from_currency):
    """Returns a tuple: (converted_amount_usd, exchange_rate_used)."""
    amount_dec = Decimal(str(amount))
    currency = from_currency.upper().strip()

    if currency == "USD":
        return round(amount_dec, 2), Decimal("1.000000")

    url = "https://" + ".".join(["open", "er-api", "com"]) + f"/v6/latest/{currency}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        if data.get("result") == "success" and "USD" in data.get("rates", {}):
            rate = Decimal(str(data["rates"]["USD"]))
            ExchangeRate.objects.update_or_create(
                from_currency=currency,
                to_currency="USD",
                defaults={"rate": rate},
            )
            return round(amount_dec * rate, 2), rate
    except Exception as e:
        logger.warning(f"Live API failed for {currency}, checking last saved rate. Error: {e}")

    # Fallback 1: Last successful rate saved in SQLite
    last_saved = ExchangeRate.objects.filter(from_currency=currency, to_currency="USD").first()
    if last_saved:
        return round(amount_dec * last_saved.rate, 2), last_saved.rate

    # Fallback 2: Safety default if never fetched online before
    safety_rate = INITIAL_SAFETY_RATES.get(currency, Decimal("1.000000"))
    return round(amount_dec * safety_rate, 2), safety_rate



#Mpesa charges tracker
def calculate_mpesa_charge(amount, currency, mpesa_type="SEND_MONEY"):
    """Calculates the official Safaricom M-Pesa transaction fee in KES."""
    if currency.upper() != "KES" or mpesa_type in ("BUY_GOODS", "NONE"):
        return Decimal("0.00")

    amt = Decimal(str(amount))
    if amt <= 0:
        return Decimal("0.00")

    if mpesa_type == "SEND_MONEY":
        bands = [
            (100, 0), (500, 7), (1000, 13), (1500, 23), (2500, 33),
            (3500, 53), (5000, 57), (7500, 78), (10000, 90),
            (15000, 100), (20000, 105), (250000, 108),
        ]
    elif mpesa_type == "POCHI":
        bands = [
            (200, 0), (500, 7), (1000, 13), (1500, 23), (2500, 33), (250000, 50),
        ]
    elif mpesa_type == "WITHDRAW_AGENT":
        bands = [
            (49, 0), (100, 11), (2500, 29), (3500, 52), (5000, 69),
            (7500, 87), (10000, 115), (15000, 167), (20000, 185),
            (35000, 197), (50000, 278), (250000, 309),
        ]
    else:
        return Decimal("0.00")

    for max_amt, fee in bands:
        if amt <= max_amt:
            return Decimal(str(fee)).quantize(Decimal("0.01"))
    return Decimal("0.00")

