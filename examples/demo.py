"""Demo for mimo-invoice-generator."""
import asyncio, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from core.engine import InvoiceEngine

async def main():
    engine = InvoiceEngine()
    print("💰 Invoice Generator Demo\n")
    result = await engine.generate_invoice(
        client="Acme Corporation",
        services=[{"description": "Web Design", "quantity": 1, "rate": 2500}, {"description": "SEO Audit", "quantity": 1, "rate": 500}],
        currency="USD", tax_rate=10
    )
    print("Invoice:", result.get("invoice_number"))
    print("Subtotal:", result.get("subtotal"))
    print("Total:", result.get("total"))

if __name__ == "__main__":
    asyncio.run(main())
