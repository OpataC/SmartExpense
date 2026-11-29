from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Category(models.Model):
    # """Stores expense categories (e.g., Food & Dining, Transport, Utilities)."""

    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Expense(models.Model):
    # """Represents an individual expense recorded by a user with multi-currency & M-Pesa fee tracking."""

    CURRENCY_CHOICES = [
        ("KES", "KES - Kenyan Shilling"),
        ("USD", "USD - US Dollar"),
        ("EUR", "EUR - Euro"),
        ("GBP", "GBP - British Pound"),
        ("UGX", "UGX - Ugandan Shilling"),
        ("TZS", "TZS - Tanzanian Shilling"),
    ]

    MPESA_TYPE_CHOICES = [
        ("BUY_GOODS", "Buy Goods / Till (Free)"),
        ("SEND_MONEY", "Send Money (Person / Other Network)"),
        ("POCHI", "Pochi la Biashara"),
        ("WITHDRAW_AGENT", "Withdraw at M-Pesa Agent"),
        ("NONE", "Non-M-Pesa / No Charge"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="expenses")
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="KES")
    mpesa_type = models.CharField(max_length=20, choices=MPESA_TYPE_CHOICES, default="SEND_MONEY")
    mpesa_charge = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="expenses"
    )
    exchange_rate = models.DecimalField(max_digits=14, decimal_places=6, default=1.000000)
    converted_amount_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.title} - {self.amount} {self.currency}"


class ExchangeRate(models.Model):
    """Caches the most recently fetched live exchange rate for offline fallback."""

    from_currency = models.CharField(max_length=3)
    to_currency = models.CharField(max_length=3, default="USD")
    rate = models.DecimalField(max_digits=14, decimal_places=6)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("from_currency", "to_currency")

    def __str__(self):
        return (
            f"1 {self.from_currency} = {self.rate} {self.to_currency} "
            f"(updated {self.updated_at:%Y-%m-%d %H:%M})"
        )
