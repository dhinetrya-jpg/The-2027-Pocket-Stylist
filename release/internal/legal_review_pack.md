# Legal Counsel Review Pack (`internal/legal_review_pack.md`)

Task **D3** — Prepared for qualified legal counsel review prior to scaling commercial sales across **United States, United Kingdom, European Union (including Italy), Canada (including Quebec), Australia, Switzerland, and Georgia**.

> **Important Scope Note:** This document contains **factual product architecture descriptions** and **open questions for legal counsel** — it does **not** constitute legal conclusions or legal advice.

---

## 1. Customer-Facing Legal Surfaces to Review

1. **Canonical Policy Tokens (`policy.md`):** Single source of truth injected verbatim into customer web pages, PDFs, and storefront copy.
2. **Terms of Supply & Refund Policy (`release/ship/web/terms/index.html`):** Self-guided nature of the kit, pricing/taxes, 7-Day Fix-or-Refund Promise, UK/EU cooling-off notice, Australian ACL statutory notice.
3. **Privacy Notice (`release/ship/web/privacy/index.html`):** On-device photo processing, self-hosted fonts, local browser storage, third-party payment processor role, optional AI chat guidance.
4. **Personal-Use Licence (`release/ship/web/licence/index.html`):** Single-buyer / single-gift-recipient scope, prohibition on commercial resale or AI model training.
5. **Sales Page (`release/ship/web/sales/index.html`):** Product description, pricing display (`US$19` + regional display prices), UK/EU consent text & checkout note, Australian ACL note.
6. **Volunteer & Testimonial Release (`internal/consent_form.md`):** Opt-in release for `/proof/` real-person gallery and marketing quotes.

---

## 2. Verifiable Technical & Data-Flow Facts

- **Zero Server-Side Image Processing:** When a user selects a selfie or clothing photo in `/draping-studio/`, it is decoded locally via the browser's `FileReader` API onto an HTML5 `<canvas>` (and an on-origin Web Worker `closet_worker.js` for Closet Audit). Zero image bytes leave the user's device.
- **Zero Third-Party Trackers or Off-Origin Assets:** All fonts (`DM Sans`, `Playfair Display` in WOFF2 under SIL OFL) and scripts are self-hosted on the same origin. Studio pages load zero analytics scripts, ad pixels, or third-party cookies.
- **Local Storage (`window.localStorage`):** `My Palette` stores at most 20 JSON records containing only `season`, `runnerUp`, `confidence`, `votes`, `lighting` text, `castFixApplied` boolean, and 4 optional `#RRGGBB` strings (`sampledHex`). Image data-URLs are rejected by schema validation.
- **Payment & Delivery:** Checkout, payment card capture, tax calculation, and receipt email delivery are handled by an external checkout platform (`checkout_provider` in `links.config.json`).

---

## 3. Jurisdiction-Specific Questions for Legal Counsel

### A. United States (FTC & State Digital-Goods / Consumer Protection Laws)
1. Does the framing *"self-guided styling kit"* (combined with explicit exclusions of `"accurate"`, `"guarantee"`, `"diagnosis"`, and `"professional analysis"`) satisfy FTC substantiation standards for visual styling tools?
2. Are any additional state-specific disclosures (e.g., California CCPA/CPRA notice exemptions or "Do Not Sell/Share" statement, given zero ad pixels and below-threshold volume) advisable in `/privacy/`?
3. Does the 7-Day Fix-or-Refund Promise require specific prominence or arbitration/governing-law clauses in `/terms/`?

### B. United Kingdom (Consumer Rights Act 2015, Consumer Contracts Regulations 2013 & UK GDPR)
1. Does `UK_EU_CONSENT_CHECKBOX` (*"I request immediate access to this digital kit and acknowledge that once I access or download the files, my 14-day UK/EU statutory cancellation right ends"*) satisfy Regulation 37 of the Consumer Contracts Regulations 2013 when presented as an **unticked mandatory checkbox** in checkout AND echoed on the durable-medium email receipt?
2. Under the Consumer Rights Act 2015 (Sections 34–37 on digital content quality and fitness for purpose), does our *"7-Day Fix-or-Refund Promise (in addition to your legal rights)"* align cleanly without implying a cap on statutory remedies?
3. What business name, physical trading/service address, and contact details must appear on `/terms/` and order receipts under UK E-Commerce Regulations?

### C. European Union & Italy (Directive 2011/83/EU, Directive (EU) 2019/770, GDPR & Italian Codice del Consumo)
1. For sales into Italy and other EU member states, must `/terms/`, `/privacy/`, and the checkout immediate-supply waiver be translated into **Italian** (under *Codice del Consumo* D.Lgs. 206/2005) if marketing or pricing (`€18`) targets Italian consumers?
2. Does EU Directive 2019/770 (conformity of digital content and updates) require any additional wording regarding updates or compatibility in `/terms/`?
3. Under GDPR Articles 13–14, please confirm the exact controller identity, lawful basis wording, data-subject rights list, and EU/EEA representative status required in `/privacy/`.

### D. Canada — Federal & Provincial (Including Quebec Charter of the French Language / Bill 96)
1. Under Quebec's *Charter of the French Language* (as amended by Bill 96) and Quebec's *Consumer Protection Act*, are we required to provide a **French-language version** of the website, checkout flow, Start Here PDF, and legal terms before offering or advertising the kit to residents of Quebec (or should Quebec billing addresses be geo-excluded until full French localisation is complete)?
2. Do Ontario, BC, or other provincial online contract rules require specific pre-checkout disclosure formatting or cooling-off notices for downloadable digital bundles?

### E. Australia (Australian Consumer Law — Competition and Consumer Act 2010)
1. Does `AUSTRALIA_NOTICE` (*"Australian buyers: our 7-Day Fix-or-Refund Promise applies in addition to your statutory consumer guarantees under Australian Consumer Law"*) satisfy ACCC guidance against misleading "no refund" statements for digital products?
2. Should the prescribed ACCC mandatory text for goods/services consumer guarantees be included verbatim in `/terms/`?

### F. Switzerland (Revised Federal Act on Data Protection — revFADP & UWG)
1. Under Switzerland's Price Indication Ordinance (*PBV/OIP*) and Unfair Competition Act (*UWG*), does displaying `CHF 17` alongside *"tax shown at checkout"* meet total-price transparency rules for B2C buyers in Switzerland, or must VAT-inclusive CHF pricing be shown upfront?
2. Are any revFADP-specific disclosures needed in `/privacy/` regarding the external payment processor's hosting countries?

### G. Georgia (Law of Georgia on the Protection of Consumer Rights & Personal Data Protection Law)
1. Under the 2022 Law of Georgia on the Protection of Consumer Rights, what language requirements (Georgian vs. English for cross-border digital supply) and 14-day distance-contract exceptions apply to instant digital downloads?
2. Are any additional trader identification fields required on customer receipts for buyers in Georgia?
