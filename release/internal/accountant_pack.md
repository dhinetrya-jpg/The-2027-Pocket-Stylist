# Tax & Accounting Review Pack (`internal/accountant_pack.md`)

Task **D3** — Prepared for a qualified CPA / Chartered Accountant / Indirect-Tax Specialist before enabling live checkout (`checkout_ready: true`).

> **Important Scope Note:** This pack summarises the **planned transaction flow** and lists **questions for your accountant** — it contains **no tax advice or invented statutory thresholds**.

---

## 1. Planned Product & Sales Flow Facts

- **Product Classification:** Instant-access digital styling kit (browser HTML/JS web application + downloadable PNG swatch cards, A4 PDFs, Notion template link, and `.xlsx` spreadsheet). Zero physical shipping; zero live human consultation in the US$19 SKU (`$9` optional digital directory order bump).
- **Pricing:** `US$19` one-time payment (`$9` optional digital add-on). Display equivalents shown on `/sales/`: `€18`, `£15`, `CHF 17`, `CA$25`, `A$29`.
- **Target Launch Markets:** United States, United Kingdom, European Union (including Italy), Canada, Australia, Switzerland, and Georgia.
- **Checkout Architecture (`checkout_provider` in `links.config.json`):** Can be configured either with a **Merchant of Record (MoR)** platform (e.g., Gumroad, Lemon Squeezy, Paddle) OR a **direct payment gateway** (e.g., Stripe Checkout + Stripe Tax).

---

## 2. Questions for the Accountant

### A. Merchant of Record (MoR) vs. Direct Gateway Choice
1. If we sell through a **Merchant of Record** (such as Gumroad, Lemon Squeezy, or Paddle), please confirm which indirect taxes (US state sales tax, UK VAT, EU OSS VAT, Canadian GST/HST/QST, Australian GST, Swiss VAT, Georgian VAT) the MoR collects and remits in its own name vs. any residual filing or B2B reverse-charge reporting obligations remaining on our entity.
2. What documentation (monthly MoR payout statements, platform self-billing invoices) do we need to retain for corporate income tax and audit trails in our home jurisdiction?

### B. Indirect Taxes on Electronically Supplied Services (If Using a Direct Gateway)
1. **United States:** Which states tax electronically delivered digital bundles / SaaS-like web access, and what are the current economic-nexus revenue and transaction-count registration thresholds?
2. **United Kingdom:** Does a non-UK seller of automated B2C digital downloads owe `20%` UK VAT from the **first £1 of sales** (zero threshold for non-established suppliers), requiring UK VAT registration if not using an MoR?
3. **European Union & Italy:** Does EU VAT on B2C *electronically supplied services* apply from the **first €1** for non-EU suppliers, and should registration use the **Non-Union OSS (One-Stop Shop)** scheme? Are there Italian electronic invoicing (*Sistema di Interscambio*) exemptions for non-established OSS filers?
4. **Canada:** What are the current non-resident registration thresholds and collection rules for federal **GST/HST**, **Quebec QST**, **BC PST**, **Saskatchewan PST**, and **Manitoba RST** on B2C digital products?
5. **Australia:** What is the current annual Australian turnover threshold for non-resident **GST** registration on imported digital products/services (`Simplified GST` system)?
6. **Switzerland:** What is the global vs. Swiss-sourced turnover threshold triggering mandatory Swiss VAT registration for cross-border electronic services?
7. **Georgia:** Under the Tax Code of Georgia, what VAT reverse-charge or non-resident electronic-service registration rules apply to B2C digital downloads sold to Georgian residents?

### C. Pricing Display, Payout Currency & Refund Accounting
1. Do UK, EU/Italy, Australia, or Switzerland require the headline price on `/sales/` to be **tax-inclusive**, or is MoR geo-detected tax display at checkout compliant?
2. What is the cleanest payout currency and multi-currency bank setup to minimise FX conversion fees between USD checkout pricing and our home-currency operating account, and how should 7-Day Fix-or-Refund reversals and platform fee refunds be booked?
