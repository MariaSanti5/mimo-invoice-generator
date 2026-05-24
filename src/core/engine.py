"""
Invoice Generator Engine — creates professional invoices and proposals.
"""
import os
import json
import asyncio
import aiohttp
from typing import Optional

MIMO_API_URL = "https://api.xiaomi.com/v1/chat/completions"
MIMO_MODEL = "MiMo-V2.5"

CURRENCIES = {
    "USD": {"symbol": "$", "rate": 1.0},
    "EUR": {"symbol": "€", "rate": 0.92},
    "GBP": {"symbol": "£", "rate": 0.79},
    "JPY": {"symbol": "¥", "rate": 149.5},
    "CAD": {"symbol": "CA$", "rate": 1.36},
    "AUD": {"symbol": "A$", "rate": 1.53},
}


class InvoiceEngine:
    """AI-powered invoice and proposal generator."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MIMO_API_KEY", "")

    async def _call_mimo(self, prompt: str) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": MIMO_MODEL,
            "messages": [
                {"role": "system", "content": "You are a professional accountant and proposal writer. Create accurate, well-formatted financial documents."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 2000,
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(MIMO_API_URL, json=payload, headers=headers) as resp:
                data = await resp.json()
                return data["choices"][0]["message"]["content"]

    def calculate_tax(self, subtotal: float, tax_rate: float) -> dict:
        tax = subtotal * (tax_rate / 100)
        return {"subtotal": subtotal, "tax_rate": tax_rate, "tax": round(tax, 2), "total": round(subtotal + tax, 2)}

    def convert_currency(self, amount: float, from_currency: str, to_currency: str) -> float:
        usd_amount = amount / CURRENCIES.get(from_currency, CURRENCIES["USD"])["rate"]
        return round(usd_amount * CURRENCIES.get(to_currency, CURRENCIES["USD"])["rate"], 2)

    async def generate_invoice(self, client: str, services: list, currency: str = "USD", tax_rate: float = 10.0) -> dict:
        services_text = "\n".join(f"- {s.get('description', 'Service')}: {s.get('quantity', 1)} x ${s.get('rate', 0)}" for s in services)
        prompt = (
            f"Generate a professional invoice for:\nClient: {client}\nServices:\n{services_text}\n"
            f"Currency: {currency}\nTax Rate: {tax_rate}%\n\n"
            f"Provide: invoice_number, date, due_date, line_items (with description, quantity, rate, amount), "
            f"subtotal, tax, total, payment_terms, notes\n"
            f"Format as JSON"
        )
        result = await self._call_mimo(prompt)
        try:
            parsed = json.loads(result)
        except json.JSONDecodeError:
            subtotal = sum(s.get("quantity", 1) * s.get("rate", 0) for s in services)
            parsed = {"invoice_number": "INV-001", "subtotal": subtotal, "services": services}
        calc = self.calculate_tax(parsed.get("subtotal", 0), tax_rate)
        parsed.update(calc)
        parsed["currency"] = currency
        return parsed

    async def generate_proposal(self, client: str, project: str, deliverables: list) -> dict:
        prompt = (
            f"Generate a professional project proposal for:\nClient: {client}\nProject: {project}\n"
            f"Deliverables: {', '.join(deliverables)}\n\n"
            f"Provide: executive_summary, scope, deliverables_detail, timeline, pricing, terms, next_steps\n"
            f"Format as JSON"
        )
        result = await self._call_mimo(prompt)
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"proposal": result, "client": client, "project": project}

    async def process(self, data: dict) -> dict:
        mode = data.get("mode", "invoice")
        if mode == "invoice":
            r = await self.generate_invoice(
                data.get("client", ""),
                data.get("services", []),
                data.get("currency", "USD"),
                float(data.get("tax_rate", 10))
            )
            return {**r, "status": "success"}
        elif mode == "proposal":
            r = await self.generate_proposal(data.get("client", ""), data.get("project", ""), data.get("deliverables", []))
            return {**r, "status": "success"}
        return {"error": "Invalid mode", "status": "error"}
