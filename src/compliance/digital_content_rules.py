"""
Digital-Content Functionality, Compatibility, Interoperability & Conformity Specification
(`src/compliance/digital_content_rules.py`).
Required pre-contract disclosures under UK CCR 2013 Schedule 2 / CRA 2015, EU Directive 2011/83/EU &
Directive (EU) 2019/770, Norway Digitalytelsesloven, Australia ACL, Canada provincial CPAs,
Georgia Consumer Rights Law, and India E-Commerce Rules 2020.
"""
from __future__ import annotations

from typing import Any, Dict


DIGITAL_CONTENT_SPECIFICATION: Dict[str, Any] = {
    "product_sku": "kit_2027",
    "classification": "Non-tangible digital content & client-side browser styling application (one-time purchase, non-recurring)",
    "delivery_mechanism": "Immediate electronic access after verified server-side payment confirmation via durable receipt & Start Here portals",
    "included_formats": [
        "Interactive HTML5/CSS3/ES6 Browser Studios (/app/, /draping-studio/, /blueprint/, /planner/, /gift-studio/)",
        "23 selectable-text vector PDF documents (2 Start Here portals A4 & 9:16, 16 2-page A4 Lookbooks, 7-page Method Guide, 6-page Prompt Vault, Gift Guide, Calibration Card)",
        "32 high-contrast PNG Pocket & Full Swatch Cards (1080x1920 px)",
        "Standalone 6-worksheet Microsoft Excel workbook (.xlsx, OpenXML) + optional 1-click Google Sheets template",
        "12-prompt AI Stylist Vault (browser copy-paste, PDF, and optional Notion duplicate template)",
        "OPTIONAL_OFFLINE_BACKUP.zip complete offline archive (~32 MB)",
    ],
    "explicit_exclusions": [
        "Not an in-person or human consultant colour analysis",
        "Does not promise or certify an exact seasonal match from photographs (camera white balance and displays vary)",
        "Does not include an embedded cloud AI subscription or automatic external AI API calls",
        "Does not include cloud account synchronisation across separate devices (uses local browser storage with manual JSON export/import)",
        "Does not recommend or affiliate with commercial cosmetic brand SKUs",
    ],
    "technical_requirements": {
        "supported_browsers": "Current & prior major versions of Chrome, Safari (iOS 15.4+ / macOS), Microsoft Edge, and Firefox with JavaScript, HTML5 Canvas, Web Workers, and localStorage enabled.",
        "in_app_browser_note": "Instagram, TikTok, and Facebook in-app webviews restrict file downloads; buyers must choose 'Open in Browser' (Safari or Chrome).",
        "spreadsheet_software": "Microsoft Excel 2016+, LibreOffice Calc, or Apple Numbers for the standalone .xlsx file (no Google account needed); free Google account required only if choosing the optional Google Sheets /copy template.",
        "external_ai_tools": "Optional AI Prompt Vault works via manual copy-paste into external third-party AI chat assistants (e.g., ChatGPT, Gemini, Claude). External providers operate independently under their own terms/privacy notices and may require a user account or paid subscription (not included in this purchase).",
        "offline_capabilities_and_limits": "After visiting /app/ once online, core interactive studios (~1.19 MB) work offline via Service Worker and swatch cards/lookbooks lazy-cache on first open. Checkout, order verification, refund/support submission, Google Drive, Google Sheets, Notion, and external AI services require an active internet connection.",
    },
    "updates_and_support_policy": {
        "security_and_conformity_updates": "Provided free of charge for the statutory conformity period required by the buyer's jurisdiction (minimum 2 years for EU/EEA/NO buyers under Directive (EU) 2019/770 / Digitalytelsesloven, and as required under UK CRA 2015 and Australian Consumer Law).",
        "continued_access_meaning": "Downloadable files (PDFs, PNGs, .xlsx, .zip) remain yours permanently once saved to your device; hosted web studio access is maintained with downloadable offline backup support.",
    },
}


def get_digital_content_disclosures() -> Dict[str, Any]:
    return DIGITAL_CONTENT_SPECIFICATION
