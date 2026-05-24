"""Tests for Invoice Generator Engine."""
import pytest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from utils.helpers import format_currency, generate_invoice_number, calculate_line_total, validate_invoice_data
from core.engine import InvoiceEngine

class TestHelpers:
    def test_format_currency(self):
        assert format_currency(1234.56) == "$1,234.56"
    def test_format_currency_eur(self):
        assert "€" in format_currency(100, "EUR")
    def test_invoice_number(self):
        num = generate_invoice_number()
        assert num.startswith("INV-")
    def test_line_total(self):
        assert calculate_line_total(3, 100) == 300.0
    def test_validate_valid(self):
        ok, _ = validate_invoice_data({"client": "Acme", "services": [{"description": "Work", "rate": 100}]})
        assert ok
    def test_validate_no_client(self):
        ok, _ = validate_invoice_data({"services": [{"description": "Work"}]})
        assert ok is False
    def test_validate_no_services(self):
        ok, _ = validate_invoice_data({"client": "Acme", "services": []})
        assert ok is False

class TestEngine:
    def test_engine_init(self):
        e = InvoiceEngine(api_key="test")
        assert e.api_key == "test"
    def test_calculate_tax(self):
        e = InvoiceEngine()
        r = e.calculate_tax(1000, 10)
        assert r["tax"] == 100.0
        assert r["total"] == 1100.0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
