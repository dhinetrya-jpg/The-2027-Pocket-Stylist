"""Bridge from `src/compliance/tax_configuration.py` to `src/tax/`."""
from __future__ import annotations

from src.tax.india_export_lut import evaluate_india_export_of_services
from src.tax.tax_calculator import calculate_order_pricing_and_tax, compute_threshold_alerts
from src.tax.tax_registry import TAX_REGISTRY, get_country_tax_rule

__all__ = [
    "TAX_REGISTRY",
    "get_country_tax_rule",
    "evaluate_india_export_of_services",
    "calculate_order_pricing_and_tax",
    "compute_threshold_alerts",
]
