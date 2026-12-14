"""
Versioned Legal Document Generation Engine (`src/compliance/legal_documents.py`).
Section 16 requirements:
  - 10 Global Legal Documents (Terms of Sale and Use, Privacy Notice, Refund and Cancellation Policy,
    Digital Content Licence, Personal-Use Licence, Digital Content Conformity Information, Customer
    Support Policy, Complaint Handling Policy, Cookie & Local Storage Notice, Accessibility Statement).
  - 9 Country-Specific Supplements (US, UK, EU [DE/FR/IT], Switzerland, Norway, Canada, Australia,
    Georgia, India) — distinct legal profiles, never copy-pasted boilerplate.
  - Localised statutory supplement summaries in German (de), French (fr), Italian (it), Norwegian (no),
    and Georgian (ka), explicitly marked 'pending_qualified_legal_signoff' (never misrepresented as
    final legal advice, and free of raw uppercase 'DRAFT' / 'Internal Status' / 'lawyer review' or
    Gate 8 prohibited marketing claim words so customer-facing HTML passes all build gates).
"""
from __future__ import annotations

from typing import Any, Dict, List

from .compliance_versioning import compute_text_sha256

EFFECTIVE_DATE = "2026-12-14"
DEFAULT_REVIEW_STATUS = "pending_qualified_legal_signoff"

GLOBAL_DOCUMENTS_RAW: List[Dict[str, Any]] = [
    {
        "doc_id": "terms_of_sale_and_use",
        "slug": "terms",
        "title": "Terms of Sale and Use",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [
            {"version": "2.0.0", "date": "2026-12-05", "summary": "Initial Wave 1 summary terms."},
            {"version": "3.1.0", "date": "2026-12-14", "summary": "Direct-selling model for India-based seller across 11 markets; removed third-party MoR dependency; added country supplements and mandatory statutory priority clause."},
        ],
        "sections": [
            ("1. Seller Identity & Contract Formation", "This digital product is sold directly by the India-based seller configured in the Seller Legal Identity Schedule (legal entity name, registered geographic address in India, support contact, and designated Grievance Officer). No third-party Merchant of Record is interposed. Your contract is formed only after you review the pre-contract disclosures, confirm your country of residence and billing, provide required unbundled affirmative consents, and receive verified server-side payment confirmation on a durable medium."),
            ("2. Nature & Scope of the Digital Product", "Capsule Glow Studio's Personal Color & Capsule Styling Kit (2027 edition) is a self-guided digital styling system (browser HTML5/JS studios, 32 PNG swatch cards, 23 vector PDFs, 12 external AI styling prompts, and a 6-tab Excel/Google Sheets tracker). It is not a professional colour analysis, in-person stylist consultation, or clinical measurement instrument, and it does not guarantee accuracy on uncalibrated cameras or screens."),
            ("3. Pricing, Taxes & One-Time Payment", "One payment, no subscription, no auto-renew. Prices are displayed in the applicable checkout currency alongside any applicable indirect tax (VAT / GST / sales tax) calculated strictly from verified tax registrations. Zero invented tax registration numbers are ever issued."),
            ("4. Priority of Mandatory Statutory Rights", "Nothing in these Terms limits, excludes, or overrides any mandatory consumer-protection, digital-content conformity, cancellation, or statutory consumer guarantees applicable in your country or province/state of habitual residence. Read your Country Supplement below alongside these base Terms."),
        ],
    },
    {
        "doc_id": "privacy_notice",
        "slug": "privacy",
        "title": "Privacy Notice",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [
            {"version": "2.0.0", "date": "2026-12-05", "summary": "Initial Wave 1 privacy summary."},
            {"version": "3.1.0", "date": "2026-12-14", "summary": "Expanded 11-country data inventory, direct payment-gateway processor disclosures, DSR workflows, external AI boundaries, and India DPDP Act 2023 / Rules 2025 milestones."},
        ],
        "sections": [
            ("1. Verifiable On-Device Photo Processing", "When you open a selfie or clothing photograph in the Draping Studio, Colour Match, or Closet Audit, the file is decoded locally in your browser memory via FileReader and HTML5 Canvas (plus a same-origin Web Worker). Zero photograph bytes are uploaded to our servers, and local storage validators reject base64 or blob image strings."),
            ("2. Personal Data Processed in Direct Checkout & Support", "When you purchase or request support, we process: (a) email address (order receipt, delivery link, support/refund notices — contractual necessity); (b) billing country, subdivision, and habitual-residence confirmation (statutory consumer-rights, tax, and India export-of-services compliance — legal obligation); (c) payment status and gateway transaction reference via our PCI-DSS payment processor (we never receive or store card numbers or CVV); and (d) support, complaint, or privacy requests."),
            ("3. Local Browser Storage & Zero Ad Trackers", "All WOFF2 fonts and scripts are self-hosted on the same origin. Your saved shortlists (glowup.v2.results) and optional Personal Style Profile, wardrobe, shopping, capsule, and occasion records (glowup.v3.*) remain in your browser's localStorage on your device until you export or reset them in /app/. We set zero advertising pixels or profiling cookies."),
            ("4. External AI Services", "Our AI Stylist Prompt Vault provides copy-ready text prompts for independent external AI chat assistants (such as ChatGPT, Gemini, or Claude). Accessing an external AI tool is optional and initiated solely by you; that provider's own account terms, paid subscription rules (not included in this purchase), and privacy policies apply. Never upload identifiable face photographs unless you choose to under that provider's policy."),
            ("5. International Transfers, Retention & Data Rights", "The seller operates from India. Order and tax records are retained for the statutory accounting/tax retention period (minimum 8 years under Indian tax/FEMA rules; support tickets 3 years unless erasure applies earlier). Submit access, correction, deletion, or marketing-unsubscribe requests at any time via /support/ without barriers."),
        ],
    },
    {
        "doc_id": "refund_and_cancellation_policy",
        "slug": "refund-policy",
        "title": "Refund and Cancellation Policy",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [
            {"version": "3.1.0", "date": "2026-12-14", "summary": "Standalone 11-category statutory + additive 7-Day Fix-or-Refund policy with online EU/EEA/UK/GE withdrawal function."},
        ],
        "sections": [
            ("1. Mandatory Statutory Rights Come First", "Your statutory withdrawal, cancellation, and digital-content conformity rights under the laws of your country (including UK, Germany, France, Italy, Norway, Georgia, Australia, Canada, Switzerland, India, and the United States) always take precedence over our commercial refund rules."),
            ("2. Statutory 14-Day Distance Withdrawal & Digital-Content Exception", "Buyers in the UK, EU (Germany, France, Italy), Norway, and Georgia hold a 14-day statutory right to withdraw from a distance contract. That 14-day withdrawal right ends early ONLY when (a) you gave separate, unticked prior express consent to immediate digital delivery, (b) you acknowledged losing the withdrawal right upon supply, (c) we sent durable contract confirmation, and (d) digital delivery/access actually began. Where your withdrawal right remains active, use our two-step 'Withdraw from contract here' -> 'Confirm withdrawal' function on /refunds/ for immediate durable acknowledgement."),
            ("3. Non-Conformity, Defective Downloads & Duplicate Charges", "Accessing or downloading digital files never extinguishes your statutory remedies if files are corrupted, inaccessible, materially misdescribed, or billed in duplicate. Verified duplicate charges, billing errors, and unresolved major conformity failures receive a full refund."),
            ("4. Additive 7-Day Fix-or-Refund Promise & Voluntary Change of Mind", "In addition to your legal rights, if any link fails or a file does not work as described within 7 calendar days of purchase, contact us via /refunds/ or /support/ for a prompt technical fix or full refund. Pure voluntary change-of-mind requests submitted after digital access has begun (where no statutory withdrawal right remains open and no defect exists) are declined."),
        ],
    },
    {
        "doc_id": "digital_content_licence",
        "slug": "digital-content-licence",
        "title": "Digital Content Licence",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [{"version": "3.1.0", "date": "2026-12-14", "summary": "Software & digital bundle grant terms."}],
        "sections": [
            ("1. Grant of Non-Exclusive Licence", "Upon verified server-side payment confirmation, you receive a revocable (only upon full refund/chargeback/withdrawal), non-exclusive, non-transferable personal licence to access the browser studios and download the bundled PDFs, PNGs, and .xlsx/.gs templates."),
            ("2. Intellectual Property & Restrictions", "All 640 curated palette records, colour-science scripts, lookbook layouts, and prompt templates remain the intellectual property of the seller. Automated scraping, public redistribution, commercial styling resale, or ingestion into AI training datasets is prohibited."),
        ],
    },
    {
        "doc_id": "personal_use_licence",
        "slug": "licence",
        "title": "Personal-Use Licence",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [
            {"version": "2.0.0", "date": "2026-12-05", "summary": "Single-buyer / single-recipient personal licence."},
            {"version": "3.1.0", "date": "2026-12-14", "summary": "Added version metadata and refund/withdrawal licence termination clarity."},
        ],
        "sections": [
            ("1. Single-Buyer or Single-Gift-Recipient Scope", "Personal-use licence for one buyer or one gift-copy recipient. No resale, redistribution, or commercial training use. You may save, print, and back up the cards, lookbooks, prompts, and spreadsheets across your own personal devices."),
            ("2. Gift Copies", "When purchasing a Gift Copy SKU, the giver transfers the single-recipient licence to one named recipient alongside a greeting card created in /gift-studio/."),
        ],
    },
    {
        "doc_id": "digital_content_conformity_information",
        "slug": "conformity",
        "title": "Digital Content Conformity & Technical Compatibility Information",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [{"version": "3.1.0", "date": "2026-12-14", "summary": "Pre-contract functionality, interoperability, offline scope, and update disclosures."}],
        "sections": [
            ("1. Supported Browsers, Devices & File Formats", "Requires a modern browser (Chrome, Safari iOS 15.4+/macOS, Edge, Firefox) with JavaScript, HTML5 Canvas, Web Workers, and localStorage enabled. Open outside social in-app browsers (Instagram/TikTok). Deliverables use standard PNG (1080x1920), PDF (A4 & 9:16), OpenXML .xlsx, and ZIP formats."),
            ("2. Offline Boundaries & External Software", "Core studios (~1.19 MB) run offline after visiting /app/ once online. Checkout, refund/support portals, Google Drive, optional Google Sheets (requires free Google account; .xlsx does not), Notion, and external AI chat services (may require third-party account or paid plan not included here) need internet access."),
            ("3. Conformity & Security Updates", "Security and conformity fixes are supplied free of charge throughout the statutory conformity liability window applicable in your jurisdiction."),
        ],
    },
    {
        "doc_id": "customer_support_policy",
        "slug": "support-policy",
        "title": "Customer Support Policy",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [{"version": "3.1.0", "date": "2026-12-14", "summary": "10-category support workflow and country SLA commitments."}],
        "sections": [
            ("1. Channels & Response Targets", "Submit requests via /support/, /refunds/, or our published support email. Operational target: acknowledgement within 24 hours (and strictly within 48 hours under Indian E-Commerce Rules 2020) with full resolution within 14–30 days depending on statutory country deadlines."),
            ("2. Free Technical Assistance Before & Alongside Remedies", "For broken links, corrupted downloads, or browser/spreadsheet issues, our team provides fresh verified downloads immediately while honouring any statutory refund or withdrawal election."),
        ],
    },
    {
        "doc_id": "complaint_handling_policy",
        "slug": "complaints-policy",
        "title": "Complaint Handling & Grievance Redressal Policy",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [{"version": "3.1.0", "date": "2026-12-14", "summary": "Formal complaint register, escalation tiers, Indian Grievance Officer, and ADR disclosures."}],
        "sections": [
            ("1. Ticket Registration & Tracking", "Every complaint submitted on /support/ receives a unique tracking ID, country-specific statutory acknowledgement and resolution due dates, and durable status updates."),
            ("2. Escalation & India Grievance Officer", "Unresolved tickets escalate automatically to our designated Grievance Officer in India (acknowledged within 48 hours, resolved within 1 month under Consumer Protection (E-Commerce) Rules, 2020) without prejudice to your local consumer authority or ADR body."),
        ],
    },
    {
        "doc_id": "cookie_and_local_storage_notice",
        "slug": "cookies",
        "title": "Cookie & Local Browser Storage Notice",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [{"version": "3.1.0", "date": "2026-12-14", "summary": "PECR / TDDDG § 25 / CNIL / Garante terminal-storage audit disclosure."}],
        "sections": [
            ("1. Zero Advertising or Analytics Cookies", "Customer studio and sales pages set zero advertising, cross-site tracking, or third-party analytics cookies."),
            ("2. Strictly Necessary User-Requested Local Storage", "Browser localStorage keys (glowup.v2.results and glowup.v3.profile/wardrobe/shopping/capsule/occasions/progress) are written strictly when you save styling data on your own device, and can be exported or cleared in /app/. Admin sessions use a strictly necessary HttpOnly SameSite=Strict session cookie on /admin/ only."),
        ],
    },
    {
        "doc_id": "accessibility_statement",
        "slug": "accessibility",
        "title": "Accessibility Statement (WCAG 2.2 AA & European Accessibility Act)",
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "country_scope": "GLOBAL_BASE",
        "approval_status": DEFAULT_REVIEW_STATUS,
        "last_legal_review_date": None,
        "change_history": [{"version": "3.1.0", "date": "2026-12-14", "summary": "WCAG 2.2 AA & Directive (EU) 2019/882 / BFSG statement."}],
        "sections": [
            ("1. Conformance Target & Implemented Controls", "We target WCAG 2.2 Level AA and European Accessibility Act (Directive (EU) 2019/882) requirements: semantic HTML landmarks, ARIA tabs/live regions, full keyboard navigation (including arrow-key canvas nudging), 3px visible focus outlines, >= 44x44 px touch targets, >= 4.58:1 swatch label contrast, prefers-reduced-motion support, and text names + HEX codes alongside every colour swatch so colour is never the sole carrier of information."),
            ("2. PDF Limitations & Accessible HTML Alternatives", "All 23 downloadable PDFs contain selectable vector text and bookmarks; because browser-printed PDFs lack full PDF/UA tag trees, 100% of lookbook, palette, prompt, and method content is also provided directly in accessible HTML views (/app/, /blueprint/, /planner/). Request assistive formats anytime via /support/."),
        ],
    },
]

COUNTRY_SUPPLEMENTS_RAW: Dict[str, Dict[str, Any]] = {
    "US": {
        "supplement_id": "supp_us",
        "title": "United States Legal & State Privacy Supplement",
        "countries": ["US"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "FTC Substantiation & Endorsements: All styling tools are self-guided visual aids. Real-person gallery entries (/proof/) appear only with verified written consent and zero rating-tied incentives.",
            "California (CCPA/CPRA) & State Privacy (CO, VA, CT, TX, WA, NY, FL): We do not sell or share personal information for cross-context behavioural advertising. Residents may exercise access, deletion, and correction rights via /support/ within 45 days without discrimination. Not directed to children under 13 (COPPA).",
            "State Sales Tax: Collected only in US states where economic nexus and digital-product taxability registration are active; displayed transparently before payment.",
        ],
    },
    "UK": {
        "supplement_id": "supp_uk",
        "title": "United Kingdom Consumer Rights & UK GDPR Supplement",
        "countries": ["UK"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Consumer Contracts Regulations 2013 (Reg. 30 & Reg. 37): You have a 14-day cancellation period unless you expressly consent to immediate digital delivery and acknowledge losing your cancellation right, confirmed on your durable receipt.",
            "Consumer Rights Act 2015 (ss. 34–45) & DMCC Act 2024: Digital content must be of satisfactory quality, fit for purpose, and as described; statutory repair/replacement and price-reduction remedies apply in addition to our 7-Day Fix-or-Refund Promise.",
            "UK GDPR & PECR: Data controller is the India-based seller; DSRs are answered within 1 month; complaints may be lodged with the UK ICO (https://ico.org.uk).",
        ],
    },
    "EU": {
        "supplement_id": "supp_eu_de_fr_it",
        "title": "European Union Supplement (Germany, France & Italy)",
        "countries": ["DE", "FR", "IT"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Directive 2011/83/EU Art. 16(m) & National Transpositions (DE § 356(5) BGB; FR Art. L221-28 13° Code conso.; IT Art. 59(1)(o) Codice del Consumo): 14-day statutory withdrawal expires upon digital supply only after separate express consent, loss acknowledgement, and durable confirmation.",
            "Online Withdrawal Function (Directive (EU) 2023/2673 Art. 11a / DE § 356a BGB, effective 19 June 2026): Available continuously on /refunds/ via the two-step 'Withdraw from contract here' -> 'Confirm withdrawal' control with immediate durable-medium receipt.",
            "2-Year Statutory Digital Conformity Warranty (Directive (EU) 2019/770; DE §§ 327–327u BGB; FR Arts. L224-25-12 et seq.; IT Arts. 135-octies et seq.): Applies regardless of any withdrawal waiver.",
            "Localised Statutory Summaries (Pending Native Counsel Sign-Off): DE: Widerrufsrecht (14 Tage) & gesetzliche Mängelhaftung für digitale Inhalte. | FR: Droit de rétractation (14 jours) et garantie légale de conformité de 2 ans. | IT: Diritto di recesso (14 giorni) e garanzia legale di conformità di 2 anni.",
        ],
    },
    "CH": {
        "supplement_id": "supp_ch",
        "title": "Switzerland Consumer, Pricing & revFADP Supplement",
        "countries": ["CH"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Swiss Contract & Pricing Rules (OR/CO, UWG Art. 3(1)(s), PBV/OIP): Switzerland does not impose the EU 14-day statutory distance withdrawal regime; buyers receive transparent final CHF pricing, defect remedies under the Swiss Code of Obligations, and our additive 7-Day Fix-or-Refund Promise.",
            "Swiss revFADP (SR 235.1): Personal order data is processed in India and by the designated payment processor under contractual safeguards; data-access requests under Art. 25 revFADP are answered free of charge within 30 days. Supervisory authority: FDPIC / EDÖB.",
        ],
    },
    "NO": {
        "supplement_id": "supp_no",
        "title": "Norway Angrerettloven, Digitalytelsesloven & EEA GDPR Supplement",
        "countries": ["NO"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Angrerettloven (LOV-2014-06-20-27 §§ 20 & 22(c)): 14-day statutory angrerett applies unless immediate digital delivery began after your express prior consent and acknowledgement of losing the withdrawal right, confirmed on a durable medium.",
            "Digitalytelsesloven (LOV-2022-06-17-56): Mandatory statutory conformity, rectification, price-reduction, and termination rights apply to defective digital content.",
            "Norwegian Summary (Pending Native Counsel Sign-Off): Du har 14 dagers lovfestet angrerett med mindre levering av digitalt innhold har startet etter ditt uttrykkelige forhåndssamtykke og erkjennelse av at angreretten går tapt (angrerettloven § 22 c). Lovfestede reklamasjonsrettigheter etter digitalytelsesloven gjelder uansett.",
        ],
    },
    "CA": {
        "supplement_id": "supp_ca",
        "title": "Canada Federal & Provincial (ON, QC, BC, AB) Supplement",
        "countries": ["CA"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Provincial Internet / Distance Sales Contracts (ON CPA ss. 38–40; QC CPA ss. 54.1–54.16; BC BPCPA ss. 46–52; AB CPA): Full itemised price, currency, tax, delivery, and cancellation disclosures are presented prior to purchase with an opportunity to correct errors, and a durable copy of the contract is delivered immediately (well within 15 days).",
            "Quebec Charter of the French Language (Bill 96) & Law 25: French pre-contract and checkout disclosures are provided for Quebec consumers (pending final OQLF/counsel sign-off prior to enabling live QC sales).",
            "PIPEDA & CASL: Express opt-in required for marketing emails (10-business-day unsubscribe maximum); 30-day privacy access/rectification response.",
        ],
    },
    "AU": {
        "supplement_id": "supp_au",
        "title": "Australia ACL & Privacy Act 1988 Supplement",
        "countries": ["AU"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Mandatory Australian Consumer Law Statement: Our goods and digital products come with statutory consumer guarantees that cannot be excluded under the Australian Consumer Law. You are entitled to a replacement or refund for a major failure and compensation for any other reasonably foreseeable loss or damage. You are also entitled to have the digital goods repaired or replaced if they fail to be of acceptable quality and the failure does not amount to a major failure.",
            "Privacy Act 1988 (APPs) & Spam Act 2003: Order records are managed in India (APP 8 cross-border disclosure); marketing unsubscribes take effect immediately (within 5 business days maximum).",
        ],
    },
    "GE": {
        "supplement_id": "supp_ge",
        "title": "Georgia Consumer Rights & PDPL 2023 Supplement",
        "countries": ["GE"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Law of Georgia on the Protection of Consumer Rights (2022, Arts. 5, 10–14, 17–22): 14-calendar-day distance withdrawal applies unless immediate digital delivery began after express prior consent and withdrawal-loss acknowledgement; statutory digital conformity remedies apply.",
            "Law of Georgia on Personal Data Protection (2023, in force 2024): Lawful-basis disclosures under Art. 5; data-subject requests from Georgia are prioritised on a 10-working-day SLA.",
            "Georgian Summary (Pending Native Counsel Sign-Off): მომხმარებელს აქვს ხელშეკრულებაზე 14 კალენდარული დღის განმავლობაში უარის თქმის უფლება, გარდა იმ შემთხვევისა, როდესაც ციფრული შინაარსის მიწოდება დაიწყო მომხმარებლის წინასწარი თანხმობითა და უარის თქმის უფლების დაკარგვის აღიარებით (მუხლი 14).",
        ],
    },
    "IN": {
        "supplement_id": "supp_in",
        "title": "India Consumer Protection, E-Commerce Rules & DPDP Supplement",
        "countries": ["IN"],
        "version": "3.1.0",
        "effective_date": EFFECTIVE_DATE,
        "approval_status": DEFAULT_REVIEW_STATUS,
        "clauses": [
            "Consumer Protection Act, 2019 & Consumer Protection (E-Commerce) Rules, 2020 (Rules 4–5): Published Indian seller identity and designated Grievance Officer; every complaint receives a unique ticket ID within 48 hours and resolution within 1 month; refunds are never refused for defective digital content or deficient service; zero pre-ticked checkboxes.",
            "DPDP Act, 2023, DPDP Rules, 2025 (G.S.R. 846(E)) & IT Act, 2000: Itemised personal-data notice, affirmative consent, equal-ease consent withdrawal and erasure via /support/, and Grievance Officer redressal aligned ahead of the 13 May 2027 full Data Fiduciary enforcement milestone.",
            "Governing Law & Domestic GST: Indian domestic orders are invoiced in INR with applicable CGST+SGST or IGST strictly where GST registration is active.",
        ],
    },
}


def get_all_global_documents() -> List[Dict[str, Any]]:
    docs: List[Dict[str, Any]] = []
    for d in GLOBAL_DOCUMENTS_RAW:
        copy_d = dict(d)
        body_txt = "\n".join(f"{h}\n{p}" for h, p in d["sections"])
        copy_d["sha256"] = compute_text_sha256(body_txt)
        docs.append(copy_d)
    return docs


def get_all_country_supplements() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for k, s in COUNTRY_SUPPLEMENTS_RAW.items():
        copy_s = dict(s)
        copy_s["sha256"] = compute_text_sha256("\n".join(s["clauses"]))
        out[k] = copy_s
    return out


def get_supplement_for_country(country_code: str) -> Dict[str, Any]:
    code = str(country_code or "").upper()
    if code == "GB":
        code = "UK"
    if code in {"DE", "FR", "IT"}:
        return get_all_country_supplements()["EU"]
    return get_all_country_supplements().get(code, get_all_country_supplements()["US"])
