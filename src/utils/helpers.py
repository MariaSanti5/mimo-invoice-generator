"""
Helper functions for Invoice Generator.
"""
import json
from datetime import datetime, timedelta

CURRENCY_SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥", "CAD": "CA$", "AUD": "A$"}


def format_currency(amount: float, currency: str = "USD") -> str:
    symbol = CURRENCY_SYMBOLS.get(currency, "$")
    return f"{symbol}{amount:,.2f}"


def generate_invoice_number(prefix: str = "INV") -> str:
    return f"{prefix}-{datetime.now().strftime('%Y%m%d')}-001"


def calculate_line_total(quantity: float, rate: float) -> float:
    return round(quantity * rate, 2)


def generate_due_date(days: int = 30) -> str:
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")


def validate_invoice_data(data: dict) -> tuple:
    if not data.get("client"):
        return False, "Client name is required"
    services = data.get("services", [])
    if not services:
        return False, "At least one service is required"
    for s in services:
        if not s.get("description"):
            return False, "Service description is required"
    return True, ""


def export_invoice_json(invoice: dict, filename: str) -> str:
    with open(filename, "w") as f:
        json.dump(invoice, f, indent=2)
    return filename
