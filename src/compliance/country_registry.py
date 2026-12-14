"""
Central 11-Country Legal Configuration Registry & Connecting-Factor Resolver (`src/compliance/country_registry.py`).

Seller Base: India (`IN`).
Commercial Model: Direct sales via configurable payment gateway (Gumroad excluded).
Target Markets (11): US, UK, DE, IT, CH, FR, NO, CA, AU, GE, IN.

Every rule records primary legislation, section/article, official government/regulator URL,
verification date (2026-12-14), commencement notes, and approval status ('awaiting_professional_review').
Never relies solely on IP geolocation. Mandatory statutory consumer rights always override seller policy.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

VERIFICATION_DATE = "2026-12-14"

COUNTRY_ALIASES: Dict[str, str] = {
    "GB": "UK",
    "UK": "UK",
    "USA": "US",
    "US": "US",
    "DE": "DE",
    "IT": "IT",
    "CH": "CH",
    "FR": "FR",
    "NO": "NO",
    "CA": "CA",
    "AU": "AU",
    "GE": "GE",
    "IN": "IN",
}

SUPPORTED_COUNTRIES_ORDER: List[str] = ["US", "UK", "DE", "IT", "CH", "FR", "NO", "CA", "AU", "GE", "IN"]


def normalise_country_code(code: Optional[str]) -> str:
    raw = str(code or "").strip().upper()
    if raw in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[raw]
    raise ValueError(f"Unsupported or unknown country code: {code!r}")


COUNTRY_REGISTRY: Dict[str, Dict[str, Any]] = {
    "US": {
        "country_code": "US",
        "iso_alpha2": "US",
        "name": "United States",
        "region_group": "NORTH_AMERICA",
        "preferred_languages": ["en"],
        "default_language": "en",
        "local_language_mandatory_for_contract": False,
        "display_currency": "USD",
        "subdivision_required": True,
        "subdivision_label": "State",
        "priority_subdivisions": {
            "CA": {"name": "California", "privacy_statute": "CCPA / CPRA (Cal. Civ. Code § 1798.100 et seq.)", "digital_tax_rule": "remote_software_exempt_verify_updates", "nexus_usd": 500000, "nexus_tx": None},
            "NY": {"name": "New York", "privacy_statute": "NY GBL §§ 349–350 & SHIELD Act", "digital_tax_rule": "prewritten_software_taxable_verify_classification", "nexus_usd": 500000, "nexus_tx": 100},
            "TX": {"name": "Texas", "privacy_statute": "TDPSA (Tex. Bus. & Com. Code Ch. 541, eff. Jul 1, 2024)", "digital_tax_rule": "digital_products_and_80pct_data_processing_taxable", "nexus_usd": 500000, "nexus_tx": None},
            "FL": {"name": "Florida", "privacy_statute": "FDUTPA & FDBR", "digital_tax_rule": "pure_digital_generally_exempt", "nexus_usd": 100000, "nexus_tx": None},
            "WA": {"name": "Washington", "privacy_statute": "WA CPA & My Health My Data Act (non-biometric scope check)", "digital_tax_rule": "digital_goods_and_automated_services_taxable", "nexus_usd": 100000, "nexus_tx": 200},
            "CO": {"name": "Colorado", "privacy_statute": "Colorado Privacy Act (C.R.S. § 6-1-1301 et seq.)", "digital_tax_rule": "verify_digital_goods_rule_and_home_rule_cities", "nexus_usd": 100000, "nexus_tx": None},
            "VA": {"name": "Virginia", "privacy_statute": "VCDPA (Va. Code § 59.1-575 et seq.)", "digital_tax_rule": "electronic_software_generally_exempt", "nexus_usd": 100000, "nexus_tx": 200},
            "CT": {"name": "Connecticut", "privacy_statute": "CTDPA (Conn. Gen. Stat. § 42-515 et seq.)", "digital_tax_rule": "digital_goods_and_data_processing_taxable_verify_rate", "nexus_usd": 100000, "nexus_tx": 200},
            "OTHER": {"name": "Other US State / Territory", "privacy_statute": "FTC Act Sec. 5 & applicable state consumer/privacy law", "digital_tax_rule": "state_specific_economic_nexus_review", "nexus_usd": 100000, "nexus_tx": 200},
        },
        "statutory_withdrawal_days": 0,
        "has_statutory_distance_cooling_off": False,
        "requires_immediate_supply_consent": False,
        "requires_withdrawal_loss_ack": False,
        "requires_online_withdrawal_button": False,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Express warranty, state implied warranties / UDAP laws, and FTC Act Section 5 prohibition on deceptive or unsubstantiated product claims apply regardless of voluntary refund policy.",
        "price_display_mode": "tax_exclusive_with_checkout_tax_line",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Federal Trade Commission (FTC)", "url": "https://www.ftc.gov"},
            {"name": "California Privacy Protection Agency (CPPA)", "url": "https://cppa.ca.gov"},
            {"name": "Federation of Tax Administrators (State Tax Agencies)", "url": "https://taxadmin.org/fta-members/"},
        ],
        "legal_references": [
            {"legislation": "Federal Trade Commission Act", "section": "15 U.S.C. § 45 (Section 5); 16 CFR Part 255 (Endorsement Guides)", "source_url": "https://www.ftc.gov/legal-library/browse/statutes/federal-trade-commission-act", "requirement": "Substantiation of product claims; prohibition on deceptive efficacy/testimonial claims."},
            {"legislation": "CAN-SPAM Act", "section": "15 U.S.C. §§ 7701–7713", "source_url": "https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business", "requirement": "Physical postal address, clear sender identity, and working opt-out honoured within 10 business days."},
            {"legislation": "COPPA", "section": "15 U.S.C. §§ 6501–6506; 16 CFR Part 312", "source_url": "https://www.ftc.gov/legal-library/browse/rules/childrens-online-privacy-protection-rule-coppa", "requirement": "Product not directed to children under 13; age-scope disclosure and zero child data collection."},
            {"legislation": "CCPA / CPRA", "section": "Cal. Civ. Code §§ 1798.100–1798.199.100", "source_url": "https://leginfo.legislature.ca.gov/", "requirement": "Collection notice, zero sale/sharing of personal data, access/deletion/correction rights."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "UK": {
        "country_code": "UK",
        "iso_alpha2": "GB",
        "name": "United Kingdom",
        "region_group": "UK",
        "preferred_languages": ["en"],
        "default_language": "en",
        "local_language_mandatory_for_contract": True,
        "display_currency": "GBP",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 14,
        "has_statutory_distance_cooling_off": True,
        "requires_immediate_supply_consent": True,
        "requires_withdrawal_loss_ack": True,
        "requires_online_withdrawal_button": True,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under Consumer Rights Act 2015 ss. 34–45, digital content must be of satisfactory quality, fit for a particular purpose, and as described; buyers retain statutory repair/replacement and price-reduction remedies even after waiving the 14-day cancellation period.",
        "price_display_mode": "vat_inclusive_required_when_registered",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "UK Legislation (GOV.UK)", "url": "https://www.legislation.gov.uk"},
            {"name": "Competition and Markets Authority (CMA)", "url": "https://www.gov.uk/government/organisations/competition-and-markets-authority"},
            {"name": "Information Commissioner's Office (ICO)", "url": "https://ico.org.uk"},
            {"name": "HM Revenue & Customs (HMRC)", "url": "https://www.gov.uk/government/organisations/hm-revenue-customs"},
        ],
        "legal_references": [
            {"legislation": "Consumer Contracts (Information, Cancellation and Additional Charges) Regulations 2013", "section": "Regulations 13, 14, 16, 30, 37", "source_url": "https://www.legislation.gov.uk/uksi/2013/3134/contents", "requirement": "Pre-contract Schedule 2 disclosures, 14-day cancellation right, Reg. 37 express prior consent + loss-of-right acknowledgement + Reg. 16 durable confirmation."},
            {"legislation": "Consumer Rights Act 2015", "section": "Chapter 3 (Sections 33–47)", "source_url": "https://www.legislation.gov.uk/ukpga/2015/15/part/1/chapter/3", "requirement": "Digital content conformity standards and mandatory repair, replacement, price reduction, and damage remedies."},
            {"legislation": "Digital Markets, Competition and Consumers Act 2024", "section": "Part 3 (CMA direct enforcement, commenced April 2025) & Part 4 (Unfair commercial practices / fake reviews)", "source_url": "https://www.legislation.gov.uk/ukpga/2024/13/contents", "requirement": "Transparent total pricing (no drip fees), ban on fake/incentivised reviews, CMA administrative enforcement compliance."},
            {"legislation": "UK GDPR, Data Protection Act 2018 & PECR 2003", "section": "Articles 6, 12–22, 27 UK GDPR; PECR Reg. 6 & 22", "source_url": "https://ico.org.uk/for-organisations/", "requirement": "Transparent privacy notice, opt-in electronic marketing consent, non-essential storage rules, DSR handling within 1 month."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "DE": {
        "country_code": "DE",
        "iso_alpha2": "DE",
        "name": "Germany",
        "region_group": "EU",
        "preferred_languages": ["de", "en"],
        "default_language": "de",
        "local_language_mandatory_for_contract": True,
        "display_currency": "EUR",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 14,
        "has_statutory_distance_cooling_off": True,
        "requires_immediate_supply_consent": True,
        "requires_withdrawal_loss_ack": True,
        "requires_online_withdrawal_button": True,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under §§ 327–327u BGB (transposing Directive (EU) 2019/770), digital products must meet objective and subjective conformity and update obligations for the statutory liability period; § 356(5) BGB waiver affects only the 14-day Widerrufsrecht, never defect remedies.",
        "price_display_mode": "vat_inclusive_required_panggv",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "EUR-Lex (European Union Law)", "url": "https://eur-lex.europa.eu"},
            {"name": "Gesetze im Internet (BMJ Germany)", "url": "https://www.gesetze-im-internet.de"},
            {"name": "BfDI (Federal Commissioner for Data Protection)", "url": "https://www.bfdi.bund.de"},
            {"name": "BZSt (Federal Central Tax Office - OSS)", "url": "https://www.bzst.de"},
        ],
        "legal_references": [
            {"legislation": "Bürgerliches Gesetzbuch (BGB) & EGBGB Art. 246a", "section": "§§ 312d, 312j ('zahlungspflichtig bestellen'), 355, 356(5), 356a (online withdrawal button from 19 June 2026), 327–327u", "source_url": "https://www.gesetze-im-internet.de/bgb/", "requirement": "Pay-button clarity, 14-day Widerrufsrecht, § 356(5) separate consent + loss acknowledgement + durable confirmation, two-step online withdrawal function (Directive (EU) 2023/2673 Art. 11a), digital conformity."},
            {"legislation": "Digitale-Dienste-Gesetz (DDG) § 5 & Preisangabenverordnung (PAngV)", "section": "DDG § 5 (Impressum); PAngV § 3 (gross VAT-inclusive pricing)", "source_url": "https://www.gesetze-im-internet.de/ddg/", "requirement": "Full Impressum seller identity and total VAT-inclusive EUR display price."},
            {"legislation": "Barrierefreiheitsstärkungsgesetz (BFSG) / European Accessibility Act", "section": "Directive (EU) 2019/882 (applicable from 28 June 2025)", "source_url": "https://eur-lex.europa.eu/eli/dir/2019/882/oj", "requirement": "WCAG 2.1/2.2 AA e-commerce accessibility & published Accessibility Statement."},
            {"legislation": "EU GDPR & TDDDG (formerly TTDSG)", "section": "GDPR Arts. 6, 12–22, 27; TDDDG § 25", "source_url": "https://eur-lex.europa.eu/eli/reg/2016/679/oj", "requirement": "Privacy disclosures, 1-month DSR SLA, Art. 27 EU representative assessment, terminal storage strict-necessity check."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "FR": {
        "country_code": "FR",
        "iso_alpha2": "FR",
        "name": "France",
        "region_group": "EU",
        "preferred_languages": ["fr", "en"],
        "default_language": "fr",
        "local_language_mandatory_for_contract": True,
        "display_currency": "EUR",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 14,
        "has_statutory_distance_cooling_off": True,
        "requires_immediate_supply_consent": True,
        "requires_withdrawal_loss_ack": True,
        "requires_online_withdrawal_button": True,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under Code de la consommation Arts. L224-25-12 to L224-25-26, consumers hold a 2-year statutory conformity warranty (garantie légale de conformité) for digital content supplied in a single act.",
        "price_display_mode": "vat_inclusive_ttc_required",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Légifrance", "url": "https://www.legifrance.gouv.fr"},
            {"name": "DGCCRF (French Consumer Protection Authority)", "url": "https://www.economie.gouv.fr/dgccrf"},
            {"name": "CNIL", "url": "https://www.cnil.fr"},
        ],
        "legal_references": [
            {"legislation": "Code de la consommation & Loi Toubon (Loi n° 94-665)", "section": "Arts. L111-1, L221-5, L221-13, L221-14 ('commande avec obligation de paiement'), L221-18, L221-28 13°, L224-25-12 et seq., L612-1 (consumer mediation)", "source_url": "https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006069565/", "requirement": "French-language pre-contract disclosures, TTC pricing, Art. L221-28 13° separate consent + withdrawal-loss acknowledgement + durable confirmation, two-step online withdrawal function (from 19 June 2026), statutory conformity box & mediator disclosure."},
            {"legislation": "EU GDPR & Loi Informatique et Libertés", "section": "GDPR Arts. 6, 12–22, 27; Art. 82 LIL", "source_url": "https://www.cnil.fr", "requirement": "French privacy notice, DSR workflow within 1 month, Art. 27 assessment, zero non-essential trackers without consent."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "IT": {
        "country_code": "IT",
        "iso_alpha2": "IT",
        "name": "Italy",
        "region_group": "EU",
        "preferred_languages": ["it", "en"],
        "default_language": "it",
        "local_language_mandatory_for_contract": True,
        "display_currency": "EUR",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 14,
        "has_statutory_distance_cooling_off": True,
        "requires_immediate_supply_consent": True,
        "requires_withdrawal_loss_ack": True,
        "requires_online_withdrawal_button": True,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under Codice del Consumo (D.Lgs. 206/2005) Arts. 135-octies to 135-vicies ter, digital content carries mandatory 2-year statutory conformity remedies (ripristino della conformità, riduzione del prezzo, risoluzione).",
        "price_display_mode": "vat_inclusive_required",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Normattiva (Italian Official Legislation)", "url": "https://www.normattiva.it"},
            {"name": "AGCM (Autorità Garante della Concorrenza e del Mercato)", "url": "https://www.agcm.it"},
            {"name": "Garante per la protezione dei dati personali", "url": "https://www.garanteprivacy.it"},
            {"name": "Agenzia delle Entrate (OSS)", "url": "https://www.agenziaentrate.gov.it"},
        ],
        "legal_references": [
            {"legislation": "Codice del Consumo (D.Lgs. 6 settembre 2005, n. 206)", "section": "Arts. 6–9 (Italian language), 49, 51 ('ordine con obbligo di pagare'), 52, 59(1)(o), 135-octies et seq., and Art. 11a Directive 2023/2673 withdrawal function (from 19 June 2026)", "source_url": "https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2005-09-06;206", "requirement": "Italian pre-contract information, 14-day diritto di recesso, Art. 59(1)(o) express consent + loss acknowledgement + durable confirmation, online withdrawal function, 2-year digital conformity."},
            {"legislation": "EU GDPR & D.Lgs. 196/2003 (as amended by D.Lgs. 101/2018)", "section": "GDPR Arts. 6, 12–22, 27", "source_url": "https://www.garanteprivacy.it", "requirement": "Italian privacy notice, DSR workflow, Art. 27 EU representative assessment."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "CH": {
        "country_code": "CH",
        "iso_alpha2": "CH",
        "name": "Switzerland",
        "region_group": "EFTA_CH",
        "preferred_languages": ["de", "fr", "it", "en"],
        "default_language": "de",
        "local_language_mandatory_for_contract": False,
        "display_currency": "CHF",
        "subdivision_required": True,
        "subdivision_label": "Language Region",
        "priority_subdivisions": {
            "CH-DE": {"name": "German-speaking Switzerland", "language": "de"},
            "CH-FR": {"name": "French-speaking Switzerland (Romandie)", "language": "fr"},
            "CH-IT": {"name": "Italian-speaking Switzerland (Ticino)", "language": "it"},
            "CH-EN": {"name": "English Contract Preference (Switzerland)", "language": "en"},
        },
        "statutory_withdrawal_days": 0,
        "has_statutory_distance_cooling_off": False,
        "requires_immediate_supply_consent": False,
        "requires_withdrawal_loss_ack": False,
        "requires_online_withdrawal_button": False,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Switzerland has NO general statutory 14-day distance-selling withdrawal right (do not misapply EU cooling-off law). Under the Swiss Code of Obligations (OR/CO Arts. 197–210 / performance defect rules) and UWG Art. 3, buyers have defect remedies for non-conforming digital deliverables plus our voluntary 7-Day Fix-or-Refund Promise.",
        "price_display_mode": "gross_final_price_pbv_oip",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Fedlex (Swiss Federal Law)", "url": "https://www.fedlex.admin.ch"},
            {"name": "FDPIC / EDÖB (Federal Data Protection and Information Commissioner)", "url": "https://www.edoeb.admin.ch"},
            {"name": "ESTV / FTA (Swiss Federal Tax Administration)", "url": "https://www.estv.admin.ch"},
            {"name": "SECO (State Secretariat for Economic Affairs)", "url": "https://www.seco.admin.ch"},
        ],
        "legal_references": [
            {"legislation": "Federal Act Against Unfair Competition (UWG / LCD)", "section": "Art. 3(1)(s) (e-commerce seller identity, technical steps, error correction, immediate electronic order confirmation)", "source_url": "https://www.fedlex.admin.ch/eli/cc/1988/223_223_223/en", "requirement": "Clear seller identity & contact email, technical contract steps, input correction prior to order, prompt electronic confirmation."},
            {"legislation": "Price Indication Ordinance (PBV / OIP)", "section": "SR 942.211 Arts. 3–4", "source_url": "https://www.fedlex.admin.ch/eli/cc/1978/2081_2081_2081/de", "requirement": "B2C prices shown to Swiss consumers must state the actual final payable price including any applicable Swiss VAT."},
            {"legislation": "Swiss Code of Obligations (OR / CO)", "section": "SR 220 Arts. 1–18, 97 et seq., 197 et seq.", "source_url": "https://www.fedlex.admin.ch/eli/cc/27/317_321_377/en", "requirement": "Contract formation and remedies for defective or non-delivered digital goods."},
            {"legislation": "Federal Act on Data Protection (revFADP / DSG, in force 1 Sept 2023)", "section": "SR 235.1 Arts. 14 (Swiss representative assessment), 16–17 (cross-border transfer countries), 19 (information duty), 25 (access right within 30 days)", "source_url": "https://www.fedlex.admin.ch/eli/cc/2022/491/en", "requirement": "List recipient countries of personal data, 30-day free access response, separate Art. 14 high-risk/large-scale representative evaluation."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "NO": {
        "country_code": "NO",
        "iso_alpha2": "NO",
        "name": "Norway",
        "region_group": "EEA",
        "preferred_languages": ["no", "en"],
        "default_language": "no",
        "local_language_mandatory_for_contract": True,
        "display_currency": "NOK",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 14,
        "has_statutory_distance_cooling_off": True,
        "requires_immediate_supply_consent": True,
        "requires_withdrawal_loss_ack": True,
        "requires_online_withdrawal_button": True,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under Digitalytelsesloven (LOV-2022-06-17-56), Norwegian consumers hold mandatory statutory conformity, repair, price-reduction, and termination rights for defective digital content even after waiving the 14-day Angrerettloven cooling-off right.",
        "price_display_mode": "vat_inclusive_required_when_voec_registered",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Lovdata", "url": "https://lovdata.no"},
            {"name": "Forbrukertilsynet (Norwegian Consumer Authority)", "url": "https://www.forbrukertilsynet.no"},
            {"name": "Datatilsynet", "url": "https://www.datatilsynet.no"},
            {"name": "Skatteetaten (VOEC)", "url": "https://www.skatteetaten.no/en/business-and-organisation/vat-and-duties/vat/foreign/e-commerce-voec/"},
        ],
        "legal_references": [
            {"legislation": "Angrerettloven (Cancellation Act, LOV-2014-06-20-27)", "section": "§§ 8, 16, 20, 22(c) (digital content exception)", "source_url": "https://lovdata.no/dokument/NL/lov/2014-06-20-27", "requirement": "Pre-contract Norwegian disclosures, 14-day angrerett, § 22(c) express prior consent + loss acknowledgement + durable confirmation + angrerettskjema notice."},
            {"legislation": "Digitalytelsesloven (Digital Content and Services Act, LOV-2022-06-17-56)", "section": "Chapters 2–4 (in force 1 Jan 2023)", "source_url": "https://lovdata.no/dokument/NL/lov/2022-06-17-56", "requirement": "Digital functionality, compatibility, updates, and statutory remedies for non-conformity."},
            {"legislation": "Markedsføringsloven (Marketing Control Act, LOV-2009-01-09-2) & Personopplysningsloven (GDPR)", "section": "Mfl. §§ 6–8, 15 (opt-in email marketing); GDPR via EEA Agreement", "source_url": "https://lovdata.no/dokument/NL/lov/2009-01-09-2", "requirement": "Substantiated marketing claims, total price clarity, opt-in marketing, EEA GDPR privacy rights."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "CA": {
        "country_code": "CA",
        "iso_alpha2": "CA",
        "name": "Canada",
        "region_group": "NORTH_AMERICA",
        "preferred_languages": ["en", "fr"],
        "default_language": "en",
        "local_language_mandatory_for_contract": False,
        "display_currency": "CAD",
        "subdivision_required": True,
        "subdivision_label": "Province / Territory",
        "priority_subdivisions": {
            "ON": {"name": "Ontario", "language": "en", "statute": "Ontario Consumer Protection Act, 2002 (Internet Agreements ss. 38–40)", "tax_type": "HST 13% (above CAD 30,000 federal threshold)", "french_mandatory": False},
            "QC": {"name": "Quebec", "language": "fr", "statute": "Quebec Consumer Protection Act (Distance Contracts ss. 54.1–54.16), Charter of the French Language (Bill 96), Law 25 Privacy", "tax_type": "GST 5% (above CAD 30k) + QST 9.975% (Revenu Québec specified non-resident registration review — zero/CAD 30k rule verify)", "french_mandatory": True},
            "BC": {"name": "British Columbia", "language": "en", "statute": "BC Business Practices and Consumer Protection Act (Distance Sales ss. 46–52) & BC PIPA", "tax_type": "GST 5% + BC PST 7% (non-resident CAD 10,000 BC threshold review)", "french_mandatory": False},
            "AB": {"name": "Alberta", "language": "en", "statute": "Alberta Consumer Protection Act (Internet Sales Contract Regulation) & AB PIPA", "tax_type": "GST 5% only (no provincial sales tax)", "french_mandatory": False},
            "OTHER": {"name": "Other Canadian Province / Territory", "language": "en", "statute": "Applicable provincial distance-sales & federal Competition Act / PIPEDA", "tax_type": "GST/HST + applicable PST/RST (SK/MB) threshold review", "french_mandatory": False},
        },
        "statutory_withdrawal_days": 0,
        "has_statutory_distance_cooling_off": False,
        "requires_immediate_supply_consent": False,
        "requires_withdrawal_loss_ack": False,
        "requires_online_withdrawal_button": False,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Provincial Consumer Protection Acts (ON, QC, BC, AB) mandate complete pre-contract distance/internet-agreement disclosures, express opportunity to accept/decline/correct errors, delivery of a copy of the contract within 15 days, and statutory cancellation rights if disclosures or contract delivery are defective (e.g., 7/30 days under ON/BC/AB/QC distance rules), plus non-delivery/chargeback remedies.",
        "price_display_mode": "drip_pricing_prohibited_show_all_mandatory_fees_plus_tax_breakdown",
        "support_ack_hours": 24,
        "support_resolution_days": 15,
        "primary_authorities": [
            {"name": "Justice Laws Website (Canada)", "url": "https://laws-lois.justice.gc.ca"},
            {"name": "Competition Bureau Canada", "url": "https://competition-bureau.canada.ca"},
            {"name": "Office of the Privacy Commissioner of Canada (OPC)", "url": "https://www.priv.gc.ca"},
            {"name": "Canada Revenue Agency (CRA - Digital Economy GST/HST)", "url": "https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/digital-economy.html"},
            {"name": "Office québécois de la langue française (OQLF)", "url": "https://www.oqlf.gouv.qc.ca"},
        ],
        "legal_references": [
            {"legislation": "Competition Act (R.S.C., 1985, c. C-34)", "section": "Sections 52, 74.01, 74.011 (drip pricing prohibition & substantiation)", "source_url": "https://laws-lois.justice.gc.ca/eng/acts/C-34/", "requirement": "No hidden mandatory fees; truthful product performance descriptions."},
            {"legislation": "CASL (Canada's Anti-Spam Legislation, S.C. 2010, c. 23)", "section": "Sections 6, 10, 11", "source_url": "https://laws-lois.justice.gc.ca/eng/acts/E-1.6/", "requirement": "Express opt-in consent for commercial electronic messages, sender postal address, working unsubscribe within 10 business days."},
            {"legislation": "PIPEDA & Quebec Law 25 (Act respecting the protection of personal information in the private sector)", "section": "PIPEDA Schedule 1; Quebec CQLR c. P-39.1", "source_url": "https://www.priv.gc.ca/en/privacy-topics/privacy-laws-in-canada/", "requirement": "Privacy officer contact, cross-border transfer notice, 30-day access/rectification response."},
            {"legislation": "Provincial Distance / Internet Sales Statutes & Quebec Bill 96", "section": "ON CPA ss. 38–40; QC CPA ss. 54.1–54.16 & Charter of the French Language s. 55", "source_url": "https://www.legisquebec.gouv.qc.ca/", "requirement": "Itemised pre-contract disclosure, contract copy within 15 days, French contract presentation/opt-in rules for Quebec."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "AU": {
        "country_code": "AU",
        "iso_alpha2": "AU",
        "name": "Australia",
        "region_group": "APAC",
        "preferred_languages": ["en"],
        "default_language": "en",
        "local_language_mandatory_for_contract": True,
        "display_currency": "AUD",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 0,
        "has_statutory_distance_cooling_off": False,
        "requires_immediate_supply_consent": False,
        "requires_withdrawal_loss_ack": False,
        "requires_online_withdrawal_button": False,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under the Australian Consumer Law (Schedule 2, Competition and Consumer Act 2010, ss. 54–59 & 259–266), digital products come with non-excludable statutory consumer guarantees (acceptable quality, fitness for disclosed purpose, matching description). For a major failure, the consumer chooses a full refund or replacement; blanket 'no refund' statements are unlawful under ACL ss. 18 & 29(1)(m).",
        "price_display_mode": "single_total_gst_inclusive_price_when_registered",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Federal Register of Legislation (Australia)", "url": "https://www.legislation.gov.au"},
            {"name": "Australian Competition and Consumer Commission (ACCC)", "url": "https://www.accc.gov.au"},
            {"name": "Office of the Australian Information Commissioner (OAIC)", "url": "https://www.oaic.gov.au"},
            {"name": "Australian Taxation Office (ATO - Non-resident Simplified GST)", "url": "https://www.ato.gov.au/businesses-and-organisations/international-tax-for-business/non-residents-doing-business-in-australia/gst-on-imported-services-and-digital-products"},
        ],
        "legal_references": [
            {"legislation": "Competition and Consumer Act 2010 — Schedule 2 (Australian Consumer Law)", "section": "Sections 18, 29(1)(m), 48 (single pricing), 54–59, 64 (void exclusion clauses), 259–266", "source_url": "https://www.legislation.gov.au/C2004A00109/latest/text", "requirement": "Non-excludable statutory consumer guarantees; strict ban on misleading 'no refunds' claims; customer choice of refund on major failure."},
            {"legislation": "Privacy Act 1988 (Cth) — Australian Privacy Principles (APPs)", "section": "APPs 1, 5, 8 (cross-border disclosure), 12–13", "source_url": "https://www.oaic.gov.au/privacy/australian-privacy-principles", "requirement": "APP-aligned privacy notice, cross-border disclosure (India & gateway locations), access/correction & complaint process."},
            {"legislation": "Spam Act 2003 (Cth)", "section": "Sections 16–18", "source_url": "https://www.legislation.gov.au/C2004A01214/latest/text", "requirement": "Consent, accurate sender identification, functional unsubscribe honoured within 5 business days."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "GE": {
        "country_code": "GE",
        "iso_alpha2": "GE",
        "name": "Georgia",
        "region_group": "CAUCASUS",
        "preferred_languages": ["ka", "en"],
        "default_language": "ka",
        "local_language_mandatory_for_contract": True,
        "display_currency": "USD",
        "subdivision_required": False,
        "subdivision_label": None,
        "priority_subdivisions": {},
        "statutory_withdrawal_days": 14,
        "has_statutory_distance_cooling_off": True,
        "requires_immediate_supply_consent": True,
        "requires_withdrawal_loss_ack": True,
        "requires_online_withdrawal_button": True,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under the Law of Georgia on the Protection of Consumer Rights (2022), consumers have a 14-calendar-day distance-contract withdrawal right (Art. 13–14) unless non-tangible digital supply began after express prior consent and withdrawal-loss acknowledgement (Art. 14(2)), plus mandatory statutory conformity remedies.",
        "price_display_mode": "vat_inclusive_total_price_required",
        "support_ack_hours": 24,
        "support_resolution_days": 14,
        "primary_authorities": [
            {"name": "Legislative Herald of Georgia (Matsne)", "url": "https://matsne.gov.ge"},
            {"name": "Georgian Competition and Consumer Agency (GCCA)", "url": "https://gcca.gov.ge"},
            {"name": "Personal Data Protection Service of Georgia (PDPS)", "url": "https://pdps.ge"},
            {"name": "Revenue Service of Georgia (Non-Resident Digital VAT Portal)", "url": "https://nr.rs.ge"},
        ],
        "legal_references": [
            {"legislation": "Law of Georgia on the Protection of Consumer Rights (29 March 2022, in force 1 June 2022)", "section": "Articles 5 (Georgian language disclosures), 10–12 (distance pre-contract & payment-obligation button), 13–14 (14-day withdrawal & digital content exception), 17–22 (conformity)", "source_url": "https://matsne.gov.ge/en/document/view/5431441", "requirement": "Georgian-language statutory disclosures when targeting Georgian consumers, explicit payment-obligation acknowledgement, 14-day withdrawal & digital exception consent."},
            {"legislation": "Law of Georgia on Electronic Commerce (2023)", "section": "Articles 5–9", "source_url": "https://matsne.gov.ge", "requirement": "Information-society provider identity, transparent contract formation steps, electronic receipt."},
            {"legislation": "Law of Georgia on Personal Data Protection (14 June 2023, main provisions in force 1 March 2024)", "section": "Articles 5 (lawful bases), 13–21 (data subject rights & rapid 10-working-day response timelines), 37 (international transfers)", "source_url": "https://pdps.ge", "requirement": "Transparent privacy notice, lawful-basis mapping, 10-working-day DSR response target."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
    "IN": {
        "country_code": "IN",
        "iso_alpha2": "IN",
        "name": "India",
        "region_group": "INDIA_DOMESTIC",
        "preferred_languages": ["en"],
        "default_language": "en",
        "local_language_mandatory_for_contract": False,
        "display_currency": "INR",
        "subdivision_required": True,
        "subdivision_label": "State / Union Territory (for GST Place of Supply)",
        "priority_subdivisions": {
            "KA": {"name": "Karnataka"},
            "MH": {"name": "Maharashtra"},
            "DL": {"name": "Delhi"},
            "TN": {"name": "Tamil Nadu"},
            "TG": {"name": "Telangana"},
            "GJ": {"name": "Gujarat"},
            "WB": {"name": "West Bengal"},
            "UP": {"name": "Uttar Pradesh"},
            "OTHER_IN": {"name": "Other Indian State / Union Territory"},
        },
        "statutory_withdrawal_days": 0,
        "has_statutory_distance_cooling_off": False,
        "requires_immediate_supply_consent": False,
        "requires_withdrawal_loss_ack": False,
        "requires_online_withdrawal_button": False,
        "mandatory_conformity_remedy": True,
        "conformity_summary": "Under the Consumer Protection Act, 2019 (ss. 2(10), 2(11), 2(47), 84–86) and Consumer Protection (E-Commerce) Rules, 2020 (Rule 4), e-commerce entities cannot refuse refunds for defective digital goods, deficient services, deceptive descriptions, or late/failed delivery, and must publish a Grievance Officer acknowledging complaints within 48 hours and resolving them within 1 month.",
        "price_display_mode": "total_price_breakup_with_applicable_gst",
        "support_ack_hours": 48,
        "support_resolution_days": 30,
        "primary_authorities": [
            {"name": "India Code (Ministry of Law and Justice)", "url": "https://www.indiacode.nic.in"},
            {"name": "Department of Consumer Affairs", "url": "https://consumeraffairs.gov.in"},
            {"name": "Ministry of Electronics and Information Technology (MeitY)", "url": "https://www.meity.gov.in"},
            {"name": "Central Board of Indirect Taxes and Customs (CBIC) & GST Portal", "url": "https://www.gst.gov.in"},
            {"name": "Reserve Bank of India (RBI - FEMA)", "url": "https://www.rbi.org.in"},
            {"name": "Income Tax Department of India", "url": "https://www.incometax.gov.in"},
        ],
        "legal_references": [
            {"legislation": "Consumer Protection Act, 2019 & Consumer Protection (E-Commerce) Rules, 2020", "section": "CPA 2019 ss. 2(11) (deficiency), 2(47) (unfair trade practice); E-Commerce Rules 2020 Rule 4(2)–(5) (seller details, Grievance Officer 48h ack / 1-month redressal, no pre-ticked consent boxes, transparent refund breakup)", "source_url": "https://consumeraffairs.gov.in/sites/default/files/E%20commerce%20rules.pdf", "requirement": "Legal entity name, geographic address, customer care & Grievance Officer contact, ticket number within 48h, resolution within 1 month, prohibition on pre-ticked checkboxes."},
            {"legislation": "Digital Personal Data Protection Act, 2023 & DPDP Rules, 2025 (G.S.R. 846(E), notified 14 Nov 2025)", "section": "DPDP Act ss. 5–13; DPDP Rules 2025 phased commencement: Rules 1,2,17–21 in force 14 Nov 2025; Rule 4 in force 13 Nov 2026; Rules 3,5–16,22,23 mandatory by 13 May 2027 (IT Act s. 43A & SPDI Rules 2011 remain active meanwhile)", "source_url": "https://www.meity.gov.in", "requirement": "Itemised notice, free/specific/informed/unambiguous affirmative consent, easy withdrawal of consent, erasure/grievance rights, security safeguards & breach readiness."},
            {"legislation": "CGST Act, 2017 & IGST Act, 2017", "section": "CGST s. 22/24 (registration); IGST s. 2(6) (5-condition export of services), s. 12/13 (place of supply), s. 16(3) (LUT Form GST RFD-11 zero-rated export)", "source_url": "https://cbic-gst.gov.in", "requirement": "Domestic B2C CGST+SGST vs IGST by Indian state once registered; strict 5-condition verification before zero-rating exports under LUT."},
            {"legislation": "Foreign Exchange Management Act, 1999 (FEMA) & Income-tax Act, 1961", "section": "RBI OPGSP / PA-CB Master Directions (31 Oct 2023); FEMA realization timelines; Income-tax Act s. 44AA/44AB books & e-FIRA reconciliation", "source_url": "https://www.rbi.org.in", "requirement": "Settlement into Indian AD Category-I bank account via authorised PA-CB/gateway, purpose-code & e-FIRA/FIRC retention per export order."},
        ],
        "verified_date": VERIFICATION_DATE,
        "approval_status": "awaiting_professional_review",
    },
}


def get_country_config(country_code: str) -> Dict[str, Any]:
    norm = normalise_country_code(country_code)
    return COUNTRY_REGISTRY[norm]


def list_supported_countries() -> List[Dict[str, Any]]:
    return [COUNTRY_REGISTRY[c] for c in SUPPORTED_COUNTRIES_ORDER]


def resolve_applicable_jurisdiction(
    billing_country: str,
    habitual_residence_country: Optional[str] = None,
    billing_subdivision: Optional[str] = None,
    payment_instrument_country: Optional[str] = None,
    ip_hint_country: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Resolve applicable consumer-protection, privacy, and tax connecting factors WITHOUT relying
    solely on IP geolocation (Section 5 requirement).
    - If billing_country and habitual_residence_country differ, applies the MORE PROTECTIVE
      consumer-rights regime (e.g., 14-day statutory cooling-off, mandatory withdrawal button,
      or shorter complaint SLA) and flags `connecting_factor_mismatch = True` for tax/audit review.
    """
    b_code = normalise_country_code(billing_country)
    r_code = normalise_country_code(habitual_residence_country) if habitual_residence_country else b_code
    p_code = normalise_country_code(payment_instrument_country) if payment_instrument_country and payment_instrument_country.strip().upper() in COUNTRY_ALIASES else None
    ip_code = normalise_country_code(ip_hint_country) if ip_hint_country and ip_hint_country.strip().upper() in COUNTRY_ALIASES else None

    b_cfg = COUNTRY_REGISTRY[b_code]
    r_cfg = COUNTRY_REGISTRY[r_code]

    mismatch = b_code != r_code
    sub_clean = str(billing_subdivision or "").strip().upper() or None
    if b_cfg["subdivision_required"] and not sub_clean:
        sub_error = f"Subdivision ({b_cfg['subdivision_label']}) is required for {b_cfg['name']}."
    else:
        sub_error = None

    # Protective consumer-law rule: habitual residence ordinarily governs mandatory consumer protection
    # (e.g., Rome I Art. 6 / UK / EEA / QC / AU / IN rules), and if billing country offers additional
    # statutory cooling-off or button rights, preserve the union of mandatory protections.
    effective_cooling_off_days = max(b_cfg["statutory_withdrawal_days"], r_cfg["statutory_withdrawal_days"])
    has_cooling_off = bool(b_cfg["has_statutory_distance_cooling_off"] or r_cfg["has_statutory_distance_cooling_off"])
    requires_imm_consent = bool(b_cfg["requires_immediate_supply_consent"] or r_cfg["requires_immediate_supply_consent"])
    requires_loss_ack = bool(b_cfg["requires_withdrawal_loss_ack"] or r_cfg["requires_withdrawal_loss_ack"])
    requires_wd_button = bool(b_cfg["requires_online_withdrawal_button"] or r_cfg["requires_online_withdrawal_button"])
    ack_hours = min(b_cfg["support_ack_hours"], r_cfg["support_ack_hours"])
    res_days = min(b_cfg["support_resolution_days"], r_cfg["support_resolution_days"])

    # Determine subdivision metadata (e.g. Quebec French requirement or US state rules)
    sub_meta = b_cfg.get("priority_subdivisions", {}).get(sub_clean or "", {})
    french_mandatory_qc = (b_code == "CA" and sub_clean == "QC") or (r_code == "CA" and sub_clean == "QC")

    # Collect non-contradictory location evidence count for indirect tax & India export-of-services proof
    evidence_countries = [c for c in [b_code, r_code, p_code, ip_code] if c is not None]
    matching_billing_evidence = sum(1 for c in evidence_countries if c == b_code)
    any_india_factor = any(c == "IN" for c in [b_code, r_code, p_code])

    return {
        "billing_country": b_code,
        "habitual_residence_country": r_code,
        "billing_subdivision": sub_clean,
        "subdivision_metadata": sub_meta,
        "subdivision_validation_error": sub_error,
        "payment_instrument_country": p_code,
        "ip_hint_country_advisory_only": ip_code,
        "connecting_factor_mismatch": mismatch,
        "matching_location_evidence_count": matching_billing_evidence,
        "manual_tax_review_required": mismatch or (matching_billing_evidence < 2 and p_code is not None),
        "any_india_connecting_factor": any_india_factor,
        "primary_consumer_law_country": r_code,
        "effective_protections": {
            "has_statutory_distance_cooling_off": has_cooling_off,
            "statutory_withdrawal_days": effective_cooling_off_days,
            "requires_immediate_supply_consent": requires_imm_consent,
            "requires_withdrawal_loss_ack": requires_loss_ack,
            "requires_online_withdrawal_button": requires_wd_button,
            "mandatory_conformity_remedy": True,
            "french_contract_required_quebec": french_mandatory_qc,
            "support_ack_hours": ack_hours,
            "support_resolution_days": res_days,
        },
        "default_language": "fr" if french_mandatory_qc else r_cfg["default_language"],
        "display_currency": b_cfg["display_currency"],
    }
