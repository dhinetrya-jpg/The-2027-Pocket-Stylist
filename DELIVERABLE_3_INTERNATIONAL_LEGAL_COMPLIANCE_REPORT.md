# DELIVERABLE 3 — INTERNATIONAL LEGAL COMPLIANCE REPORT (11 TARGET COUNTRIES)
**Seller Jurisdiction:** India · **Commercial Model:** Direct B2C Digital Sales (Gumroad Excluded)  
**Research & Verification Date:** 14 December 2026  
**Approval Status Across All 11 Jurisdictions:** `Legally Researched & Technically Implemented — Awaiting Qualified Local Counsel & Tax Sign-Off` (Never published or activated as legally certified without counsel approval).

---

## Global Mandatory Rule Enforced Across All 11 Markets
In `src/refunds/refund_engine.py`, `src/compliance/checkout_disclosure.py`, and `src/compliance/legal_documents.py`, **mandatory statutory consumer, withdrawal, digital-conformity, and data-protection rights always supersede voluntary seller policies**. No country can accept live real-money orders (`purchasable_live = False`) until an authenticated `compliance_admin` verifies seller legal identity, tax status, legal sign-off, local-language sign-off, and direct payment gateway approval in `country_compliance_gates`.

---

## 1. United States (`US`)
- **Primary Authorities & Official Sources:**
  - Federal Trade Commission (`FTC`): https://www.ftc.gov/
  - California Privacy Protection Agency (`CPPA`): https://cppa.ca.gov/
  - Streamlined Sales Tax / State Revenue Portals: https://www.streamlinedsalestax.org/
- **Applicable Legislation:**
  - FTC Act Section 5 (`15 U.S.C. § 45` — unfair or deceptive acts/practices) & FTC Endorsement Guides (`16 C.F.R. Part 255`).
  - CAN-SPAM Act (`15 U.S.C. §§ 7701–7713` — accurate headers, physical postal address, opt-out honoured within 10 business days).
  - COPPA (`15 U.S.C. §§ 6501–6506` — product directed exclusively to general adult consumers `16+`/`18+`; zero knowing collection from children `< 13`).
  - State Consumer Protection (UDAP) & Automatic-Renewal statutes (note: product is strictly **one-time payment, non-recurring**).
  - State Privacy Laws: California CCPA/CPRA (`Cal. Civ. Code § 1798.100 et seq.`), Colorado CPA, Virginia VCDPA, Connecticut CTDPA, Texas TDPSA, Washington My Health My Data Act (note: local browser canvas pixel sampling is non-biometric and never leaves the user's device).
- **Consumer Rights & Refund Position:**
  - No federal 14-day cooling-off right for online digital downloads, **but** FTC Act Sec. 5, UCC/implied warranty rules, and state UDAP laws require full refund/remedy if digital content is defective or materially misrepresented (`digital_content_non_conformity` -> `approved_full_refund`).
  - Additive **7-Day Fix-or-Refund Promise** applies; pure post-access voluntary change-of-mind with zero defect may be declined where clearly disclosed prior to purchase.
- **Privacy Position:** Zero sale or cross-context behavioural sharing of personal data; zero server-side photo processing; self-service access, correction, deletion, and 1-click unsubscribe on `/support/`.
- **Tax Position (Priority States Assessed: `CA, NY, TX, FL, WA, CO, VA, CT`):**
  - Digital taxability varies sharply by state (`CA` & `FL` generally exempt specified non-streaming digital downloads; `WA`, `TX`, `CO`, `CT` tax specified digital products once economic nexus is crossed; `NY` & `VA` depend on software vs digital publication classification).
  - Remote-seller economic nexus thresholds (`$500,000` in `CA, TX, NY` + `100` tx in `NY`; `$100,000` in `WA, FL, CO, VA, CT` + `200` tx in `CT/VA`) are tracked per state in `src/tax/tax_registry.py` and `compute_threshold_alerts()`. Zero US sales tax is collected prior to crossing nexus or registering.
- **Implemented in Code:** US state selector (`CA, NY, TX, FL, WA, CO, VA, CT`), FTC claim/brand linter (Gate 8 + consent-gated `/proof/` gallery), US Legal Supplement (`SUPP-US`), CAN-SPAM 1-click unsubscribe, and UDAP conformity refund rule.
- **Unimplemented / Requires Professional Review:** US e-commerce counsel review of `SUPP-US` and CPA verification of `WA`/`TX`/`CO` digital SKU classification once US revenue approaches `$50,000`.

---

## 2. United Kingdom (`UK`)
- **Primary Authorities & Official Sources:**
  - Legislation.gov.uk / GOV.UK: https://www.legislation.gov.uk/
  - Competition and Markets Authority (`CMA`): https://www.gov.uk/government/organisations/competition-and-markets-authority
  - Information Commissioner's Office (`ICO`): https://ico.org.uk/
  - HM Revenue & Customs (`HMRC`): https://www.gov.uk/government/publications/vat-supplying-digital-services-to-private-consumers
- **Applicable Legislation:**
  - Consumer Rights Act 2015 (`CRA 2015`, Chapter 3 ss. 34–45 — digital content satisfactory quality, fitness for purpose, and description).
  - Consumer Contracts (Information, Cancellation and Additional Charges) Regulations 2013 (`CCR 2013`, Regs. 13, 16, 29–37).
  - Digital Markets, Competition and Consumers Act 2024 (`DMCC Act 2024`, Parts 3 & 4 — CMA direct consumer enforcement & administrative fining powers commenced April 2025; subscription chapter targeted Autumn 2026+ does not burden our strictly one-time non-recurring purchase, while drip-pricing/fake-review bans are strictly enforced).
  - UK GDPR, Data Protection Act 2018 & PECR 2003.
- **Consumer Rights & Refund Position:**
  - **14-day statutory cancellation right** under CCR 2013 Reg. 30. Under **Reg. 37**, for digital content not on a tangible medium, the consumer loses the 14-day cancellation right **only** once supply begins after the consumer gave **(a) explicit prior consent** to immediate supply, **(b) explicit acknowledgement** that the cancellation right will be lost, and **(c) the trader sent durable confirmation** under Reg. 16(2).
  - Under **CRA 2015 ss. 42–45**, non-conforming digital content entitles the consumer to repair/replacement or price reduction (up to 100% full refund if repair fails or is impossible), plus compensation under s. 46 for device damage.
- **Privacy Position:** UK GDPR lawful bases, zero tracking cookies, UK Art. 27 representative assessment logged (`src/privacy/__init__.py`), PECR explicit opt-in marketing checkbox (unticked by default).
- **Tax Position:** **ZERO registration threshold** for non-UK overseas businesses supplying B2C digital services to UK consumers (`20%` UK VAT). Direct B2C sales into the UK **must remain gated** until HMRC UK VAT registration is active and verified in `country_tax_registrations`.
- **Implemented in Code:** GBP transparent gross pricing, dual unticked CCR Reg. 37 consent & loss-acknowledgement checkboxes, durable receipt flag, 2-step online cancellation form, CRA 2015 conformity engine, and `SUPP-UK`.
- **Unimplemented / Requires Professional Review:** HMRC UK VAT registration (`GB...`), UK Art. 27 representative determination, and UK solicitor sign-off on `SUPP-UK`.

---

## 3. Germany (`DE`)
- **Primary Authorities & Official Sources:**
  - Gesetze im Internet (`BGB` / `EGBGB` / `BFSG`): https://www.gesetze-im-internet.de/bgb/
  - EUR-Lex (Directives 2011/83/EU, (EU) 2019/770, (EU) 2023/2673): https://eur-lex.europa.eu/
  - Bundeszentralamt für Steuern (`BZSt` Non-Union OSS): https://www.bzst.de/
  - BfDI: https://www.bfdi.bund.de/
- **Applicable Legislation:**
  - Bürgerliches Gesetzbuch (`BGB`) §§ 312d, 312f, 312j(3) (`"Zahlungspflichtig bestellen"` button rule), §§ 327–327u (digital products conformity), §§ 355, **356(5)** (digital-content withdrawal exception), and **§ 356a BGB** (transposing Directive (EU) 2023/2673 Art. 11a online withdrawal button from **19 June 2026**).
  - EGBGB Art. 246a; Gesetz gegen den unlauteren Wettbewerb (`UWG`); EU GDPR & BDSG; Barrierefreiheitsstärkungsgesetz (`BFSG`, in force 28 June 2025).
- **Consumer Rights & Refund Position:**
  - 14-day *Widerrufsrecht* (`§ 355 BGB`), extinguished under `§ 356(5) BGB` only when all 3 statutory prerequisites + actual digital performance occur.
  - Mandatory two-step online withdrawal button (`§ 356a BGB` / Art. 11a) active since 19 June 2026 -> implemented on `/refunds/#withdraw`.
  - Mandatory 2-year digital product conformity rights (`§§ 327–327u BGB`).
- **Privacy & Accessibility Position:** EU GDPR Art. 15–22 DSRs, EU Art. 27 assessment, zero non-essential cookies, WCAG 2.2 AA / BFSG keyboard, focus, contrast, and `>= 44x44px` tap-target compliance.
- **Tax Position:** **ZERO VAT threshold** for non-EU (Indian) B2C digital suppliers under **EU Non-Union One-Stop Shop (OSS)**; German standard VAT rate is **`19%`**.
- **Implemented in Code:** German checkout disclosures (`lang=de`), exact button label `"Zahlungspflichtig bestellen"` (`§ 312j(3) BGB`), unticked dual `§ 356(5) BGB` consents, 2-step online withdrawal function, `SUPP-EU`, and OSS gate check.
- **Unimplemented / Requires Professional Review:** EU Non-Union OSS VAT registration, EU GDPR Art. 27 representative appointment (if regular EU offering confirmed), and German *Rechtsanwalt* sign-off on German translations & Impressum/seller disclosures.

---

## 4. France (`FR`)
- **Primary Authorities & Official Sources:**
  - Légifrance (*Code de la consommation*): https://www.legifrance.gouv.fr/
  - DGCCRF: https://www.economie.gouv.fr/dgccrf
  - CNIL: https://www.cnil.fr/
  - impots.gouv.fr (Non-Union OSS): https://www.impots.gouv.fr/
- **Applicable Legislation:**
  - *Code de la consommation* Arts. L221-5, L221-13, L221-14 (`"Commande avec obligation de paiement"`), L221-18, **L221-28 13°** (digital-content withdrawal exception), online *fonctionnalité de rétractation* (Directive (EU) 2023/2673 Art. 11a from 19 June 2026), and Arts. **L224-25-12 to L224-25-26** (*garantie légale de conformité* for digital content).
  - EU GDPR & *Loi Informatique et Libertés*; Loi Toubon (French-language consumer contract disclosures); RGAA / European Accessibility Act.
- **Consumer Rights & Refund Position:**
  - 14-day *droit de rétractation*, lost only upon express prior dual consent + acknowledgement + durable confirmation + commencement of digital supply (`Art. L221-28 13°`). If dual consent was omitted, withdrawal remains valid and enforceable (`Scenario #4` tested).
  - Mandatory statutory *garantie légale de conformité* (`Arts. L224-25-12+`) + pre-litigation consumer mediation disclosure (`Arts. L612-1+`).
- **Tax Position:** **ZERO VAT threshold** via EU Non-Union OSS; French standard VAT rate is **`20%`**.
- **Implemented in Code:** French checkout disclosures (`lang=fr`, `"Commande avec obligation de paiement"`), dual unticked consents, 2-step online withdrawal function, `SUPP-EU` (with French mediation placeholder note), and OSS gate blocker.
- **Unimplemented / Requires Professional Review:** Non-Union OSS VAT registration, designation of an accredited French/EU *médiateur de la consommation* (or cross-border ADR assessment by French counsel), EU Art. 27 check, and French *avocat* translation sign-off.

---

## 5. Italy (`IT`)
- **Primary Authorities & Official Sources:**
  - Normattiva (*Codice del Consumo*, D.Lgs. 206/2005): https://www.normattiva.it/
  - AGCM: https://www.agcm.it/
  - Garante per la protezione dei dati personali: https://www.garanteprivacy.it/
  - Agenzia delle Entrate (OSS): https://www.agenziaentrate.gov.it/
- **Applicable Legislation:**
  - *Codice del Consumo* (D.Lgs. 206/2005, as amended by D.Lgs. 173/2021 & D.Lgs. 26/2023) Arts. 49, 51(2) (`"Ordine con obbligo di pagamento"`), 52, **59(1)(o)** (digital-content withdrawal exception), online withdrawal function (Directive (EU) 2023/2673 Art. 11a from 19 June 2026), and **Arts. 135-octies to 135-vicies ter** (digital conformity).
  - EU GDPR & D.Lgs. 196/2003 (as amended by D.Lgs. 101/2018); European Accessibility Act (D.Lgs. 82/2022).
- **Consumer Rights & Refund Position:**
  - 14-day *diritto di recesso*, waived only when Art. 59(1)(o) dual prior consent + acknowledgement + durable confirmation + digital performance are all satisfied.
  - Mandatory 2-year digital-content conformity warranty (*garanzia legale di conformità*).
- **Tax Position:** **ZERO VAT threshold** via EU Non-Union OSS; Italian standard IVA rate is **`22%`**.
- **Implemented in Code:** Italian checkout strings (`lang=it`, `"Ordine con obbligo di pagamento"`), preserved `i18n/it.json`, dual unticked consents, 2-step online withdrawal function, `SUPP-EU`, and OSS gate blocker.
- **Unimplemented / Requires Professional Review:** Non-Union OSS VAT registration, EU Art. 27 assessment, and Italian *avvocato* approval of Italian legal disclosures.

---

## 6. Switzerland (`CH`)
- **Primary Authorities & Official Sources:**
  - Fedlex (Swiss Federal Law): https://www.fedlex.admin.ch/
  - Federal Data Protection and Information Commissioner (`FDPIC` / `EDÖB`): https://www.edoeb.admin.ch/
  - Swiss Federal Tax Administration (`ESTV` / `AFC` Foreign Companies VAT): https://www.estv.admin.ch/
  - SECO (PBV / UWG): https://www.seco.admin.ch/
- **Applicable Legislation:**
  - Swiss Code of Obligations (`OR / CO`, SR 220 — contract formation & defect/non-performance remedies Arts. 97, 197 et seq.).
  - Federal Act Against Unfair Competition (`UWG / LCD`, SR 241, **Art. 3(1)(s)** — mandatory e-commerce trader identity, technical contract steps, input-error correction before ordering, and immediate electronic order confirmation).
  - Price Indication Ordinance (`PBV / OIP`, SR 942.211 — final gross price in CHF/displayed currency inclusive of any applicable taxes).
  - Revised Federal Act on Data Protection (`revFADP / nDSG`, SR 235.1, in force 1 September 2023) & Data Protection Ordinance (`DPO`).
  - Swiss VAT Act (`MWSTG / LTVA`, SR 641.20).
- **Consumer Rights & Refund Position:**
  - **Distinct from EU law:** Swiss federal law does **not** impose an EU-style 14-day statutory withdrawal right for online digital downloads (`has_statutory_cooling_off = False` in `country_registry.py`).
  - Customers receive our **additive 7-Day Fix-or-Refund Promise** for technical issues plus statutory OR/CO remedies for defective/non-delivered files; pure voluntary change-of-mind requests after access are lawfully declined per published policy (`Scenario #9` tested).
- **Privacy Position (`revFADP Art. 14` Assessed Separately from EU Art. 27):**
  - Under `revFADP Art. 14`, a foreign private controller needs a Swiss representative **only** if processing Swiss personal data is regular, **large-scale**, **AND poses a high risk to personality** (unlike EU Art. 27, which has no "large-scale + high-risk" prerequisite). Minimal order email billing + 100% on-device photo processing is assessed as low-risk (`not_triggered_at_launch_monitor_scale`), subject to Swiss counsel confirmation.
- **Tax Position:** Foreign suppliers of electronic services to Swiss non-taxable consumers trigger mandatory Swiss VAT (`8.1%`, requiring a Swiss fiscal representative + security deposit) once **worldwide** annual taxable turnover reaches **`CHF 100,000`**. Below `CHF 100,000` worldwide turnover, Swiss VAT registration is not mandatory.
- **Implemented in Code:** Regional language selector (`CH-DE`, `CH-FR`, `CH-IT`), CHF gross pricing, UWG Art. 3(1)(s) step & correction flow, non-EU cooling-off separation, separate Swiss Art. 14 assessment, worldwide `CHF 100,000` threshold monitor, and `SUPP-CH`.
- **Unimplemented / Requires Professional Review:** Swiss counsel sign-off on `SUPP-CH` and `DE/FR/IT` translations, and ongoing monitoring of worldwide revenue against `CHF 100,000`.

---

## 7. Norway (`NO`)
- **Primary Authorities & Official Sources:**
  - Lovdata (*Angrerettloven*, *Digitalytelsesloven*, *Markedsføringsloven*): https://lovdata.no/
  - Forbrukertilsynet (Norwegian Consumer Authority): https://www.forbrukertilsynet.no/
  - Datatilsynet: https://www.datatilsynet.no/
  - Skatteetaten (`VOEC` — VAT on E-Commerce): https://www.skatteetaten.no/en/business-and-organisation/vat-and-duties/vat/foreign/e-commerce-voec/
- **Applicable Legislation:**
  - Cancellation Act (*Angrerettloven*, `LOV-2014-06-20-27`, §§ 8, 16, 20 & **§ 22(c)** digital-content exception).
  - Digital Content and Services Act (*Digitalytelsesloven*, `LOV-2022-06-17-56` — conformity, updates, price reduction & termination/refund remedies).
  - Marketing Control Act (*Markedsføringsloven*, `LOV-2009-01-09-2`).
  - Personal Data Act (*Personopplysningsloven*, `LOV-2018-06-15-38`, incorporating EEA GDPR).
  - Norwegian VAT Act (*Merverdiavgiftsloven*).
- **Consumer Rights & Refund Position:**
  - 14-day *angrerett*, lost under `§ 22(c)` only upon express prior consent to immediate delivery + explicit acknowledgement of losing *angrerett* + durable confirmation + commencement of delivery (`Scenario #5` tested).
  - Full *Digitalytelsesloven* conformity remedies unaffected by any waiver.
- **Tax Position:** Foreign B2C suppliers of remote digital services register under Skatteetaten's simplified **VOEC** scheme (`25%` MVA) once supplies to Norwegian consumers exceed **`NOK 50,000` in any 12-month period**.
- **Implemented in Code:** Norwegian checkout disclosures (`lang=no`, `"Bestill med betalingsplikt"`), NOK display pricing, dual unticked `§ 22(c)` consents, 2-step online withdrawal support, `NOK 50,000` rolling VOEC alert, and `SUPP-NO`.
- **Unimplemented / Requires Professional Review:** Norwegian counsel sign-off on Bokmål disclosures (`SUPP-NO`) and VOEC registration prior to exceeding `NOK 50,000` in 12 months.

---

## 8. Canada (`CA`)
- **Primary Authorities & Official Sources:**
  - Justice Laws Website (Competition Act, PIPEDA, CASL): https://laws-lois.justice.gc.ca/
  - Canada Revenue Agency (`CRA` Non-Resident Digital Economy GST/HST): https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/digital-economy.html
  - Revenu Québec (Non-Resident Suppliers QST): https://www.revenuquebec.ca/en/businesses/consumption-taxes/gsthst-and-qst/special-cases-gsthst-and-qst/suppliers-outside-quebec/
  - Office of the Privacy Commissioner of Canada (`OPC`): https://www.priv.gc.ca/
- **Applicable Legislation (Federal + Priority Provinces `ON, QC, BC, AB`):**
  - Competition Act (`R.S.C., 1985, c. C-34`, s. 52 & s. 74.01(1.1) explicit drip-pricing prohibition).
  - PIPEDA (`S.C. 2000, c. 5`), Quebec **Law 25** (Act respecting the protection of personal information in the private sector), Alberta PIPA, and BC PIPA.
  - CASL (`S.C. 2010, c. 23` — strict express opt-in for commercial electronic messages + sender postal address + 60-day valid unsubscribe).
  - Provincial Internet/Distance Contract rules: Ontario *Consumer Protection Act, 2002* (`ss. 38–40`), Quebec *Consumer Protection Act* (`CQLR c. P-40.1`, `ss. 54.1–54.16`), BC *Business Practices and Consumer Protection Act* (`ss. 46–52`), Alberta *Consumer Protection Act* (`Internet Sales Contract Regulation`), and **Quebec Charter of the French Language / Bill 96** (`CQLR c. C-11` — mandatory French pre-contract disclosures and contract availability for Quebec consumers before binding them to an adhesion contract).
- **Consumer Rights & Refund Position:**
  - Statutory distance-contract cancellation rights apply if mandatory pre-contract disclosures or timely copy of the contract (`15 days`) are not provided (e.g., Ontario 7–30 day cancellation; Quebec s. 54.8–54.9 cancellation + chargeback remedy), alongside non-excludable provincial implied conformity warranties (`Scenario #7` tested).
- **Tax Position:**
  - **Federal GST/HST:** Non-resident simplified GST/HST registration (`5%` GST in `AB/BC/QC`, `13%` HST in `ON`) triggers when B2C taxable supplies to non-GST-registered Canadian consumers exceed **`CAD 30,000` over 12 months**.
  - **Provincial Taxes:** Quebec (`QST 9.975%` — `CAD 30,000` threshold) and British Columbia (`BC PST 7%` — **`CAD 10,000`** B.C. revenue threshold) have separate non-resident registration thresholds! All three are tracked in `src/tax/tax_registry.py`.
- **Implemented in Code:** Province selector (`ON, QC, BC, AB`), automatic switch to French (`lang=fr`) when `QC` is selected, CASL unticked opt-in + 1-click unsubscribe, provincial distance-contract durable receipt fields, and `SUPP-CA`.
- **Unimplemented / Requires Professional Review:** Canadian/Quebec legal review of French Bill 96 contract flow (`SUPP-CA`) and monitoring against `CAD 10,000` (`BC`) / `CAD 30,000` (`Federal/QC`).

---

## 9. Australia (`AU`)
- **Primary Authorities & Official Sources:**
  - Federal Register of Legislation (Competition and Consumer Act 2010, Vol. 3 Sch. 2 ACL): https://www.legislation.gov.au/
  - ACCC: https://www.accc.gov.au/
  - OAIC: https://www.oaic.gov.au/
  - Australian Taxation Office (`ATO` Imported Services & Digital Products): https://www.ato.gov.au/businesses-and-organisations/international-tax-for-businesses/non-resident-businesses-and-gst/gst-on-imported-services-and-digital-products
- **Applicable Legislation:**
  - **Australian Consumer Law (`ACL`)** — Schedule 2 to the *Competition and Consumer Act 2010 (Cth)*: ss. 18 (misleading/deceptive conduct), **29(1)(m)** (false/misleading representations concerning the existence or exclusion of statutory consumer guarantees), 54–59 (statutory consumer guarantees of acceptable quality, fitness for disclosed purpose, and match to description), **64** (voids any contract term purporting to exclude/restrict ACL guarantees), and 259–266 (consumer remedies).
  - *Privacy Act 1988 (Cth)* (Australian Privacy Principles, incl. APP 1 & APP 8 cross-border disclosure to India) & *Spam Act 2003 (Cth)* (express/inferred consent + functional unsubscribe honoured within **5 business days**).
- **Consumer Rights & Refund Position:**
  - **Strict Prohibition Honoured:** Zero blanket "no refund" wording appears anywhere in the application. Every policy and checkout view states that our goods and digital content come with **statutory consumer guarantees** that cannot be excluded under the Australian Consumer Law: for a **major failure**, the Australian customer is entitled to **choose a full refund** or replacement, and to compensation for reasonably foreseeable loss (`Scenario #6` tested, even after downloading!).
- **Tax Position:** Simplified ATO non-resident GST (`10%`) registration is mandatory only once Australian-connected B2C turnover reaches **`AUD 75,000` in a 12-month period**.
- **Implemented in Code:** AUD transparent single-figure pricing, mandatory ACL notice on `/checkout/`, `/terms/`, and `SUPP-AU`, ACL major-failure full-refund election in `refund_engine.py`, immediate Spam Act unsubscribe, and `AUD 75,000` threshold monitor.
- **Unimplemented / Requires Professional Review:** Australian solicitor review of `SUPP-AU` and ongoing monitoring against `AUD 75,000` 12-month turnover.

---

## 10. Georgia (`GE`)
- **Primary Authorities & Official Sources:**
  - Legislative Herald of Georgia (`Matsne`): https://matsne.gov.ge/
  - Georgian National Competition and Consumer Agency (`GCCA`): https://gcca.gov.ge/
  - Personal Data Protection Service of Georgia (`PDPS`): https://pdps.ge/
  - Revenue Service of Georgia (Non-Resident Digital VAT Portal): https://nr.rs.ge/
- **Applicable Legislation:**
  - *Law of Georgia on the Protection of Consumer Rights* (`2022`, enforced by GCCA — Art. 5 Georgian-language information obligation for offers in Georgia, Arts. 10–12 distance-contract disclosures & payment-obligation acknowledgement, Arts. 13–14 14-day unconditional withdrawal right & digital-content immediate-performance exception, Arts. 17–22 conformity remedies).
  - *Law of Georgia on Personal Data Protection* (`2023`, core provisions in force 1 March 2024 — Art. 5 lawful bases, breach notification within 72h, and **10-working-day** statutory response deadline for data-subject access/rectification/erasure requests!).
  - *Tax Code of Georgia* (reverse/non-resident VAT on electronically supplied B2C services).
- **Consumer Rights & Refund Position:**
  - 14-day distance-contract withdrawal right (`Art. 13`), waived for digital content not supplied on a tangible medium only upon the consumer's prior express consent and acknowledgement of losing the withdrawal right (`Art. 14`), plus statutory digital conformity remedies (`Scenario #10` tested).
- **Privacy Position:** Enforces **10-working-day** (`14` calendar day conservative target) DSR deadline in `src/privacy/__init__.py` (`STATUTORY_DSR_DAYS["GE"] = 10`).
- **Tax Position:** **ZERO turnover threshold** for foreign suppliers providing digital/electronic services to individuals in Georgia — requires simplified electronic registration on `nr.rs.ge` and quarterly `18%` Georgian VAT accounting/remittance by the 20th of the month following each quarter. Direct B2C sales into Georgia **must remain gated** until `nr.rs.ge` VAT registration is active.
- **Implemented in Code:** Georgian-language checkout & statutory rights disclosures (`lang=ka`, `"შეკვეთა გადახდის ვალდებულებით"`), dual unticked Art. 14 consents, 14-day withdrawal & conformity engine, 10-day DSR & complaint SLA, `nr.rs.ge` zero-threshold blocker, and `SUPP-GE`.
- **Unimplemented / Requires Professional Review:** Registration on `nr.rs.ge` (`18%` VAT) and native Georgian counsel verification of Georgian-language legal disclosures (`SUPP-GE`).

---

## 11. India (`IN` — Seller Home Jurisdiction & Domestic Target Market)
- **Primary Authorities & Official Sources:**
  - India Code (CPA 2019, CGST/IGST Acts, IT Act 2000, FEMA 1999, DPDP Act 2023): https://www.indiacode.nic.in/
  - Department of Consumer Affairs (E-Commerce Rules 2020): https://consumeraffairs.nic.in/
  - CBIC / GST Portal: https://www.gst.gov.in/
  - Reserve Bank of India (`RBI` PA-CB Master Directions): https://www.rbi.org.in/
  - Ministry of Electronics and Information Technology (`MeitY` — DPDP Act 2023 & DPDP Rules 2025 `G.S.R. 846(E)`): https://www.meity.gov.in/
- **Applicable Legislation:**
  - *Consumer Protection Act, 2019* (`CPA 2019`, ss. 2(10) defect, 2(11) deficiency, 2(47) unfair trade practice) & *Consumer Protection (E-Commerce) Rules, 2020* (Rules 4 & 5: mandatory display of legal entity name, geographic address, contact details, **Grievance Officer** name/contact, **ticket acknowledgement within 48 hours**, **resolution within 1 month**, total price breakup, country of origin `India`, and **prohibition on pre-ticked consent checkboxes** under Rule 4(9) & CCPA Dark Patterns Guidelines 2023).
  - *CGST Act, 2017* & *IGST Act, 2017* (SAC `998439` / `998314` `18%` GST on domestic supplies; **IGST s. 2(6)** 5-condition Export of Services; **IGST s. 16(3)** zero-rated export under annual **Form GST RFD-11 LUT** without IGST payment; CGST s. 24 inter-state/export registration analysis).
  - *Foreign Exchange Management Act, 1999 (`FEMA`)* & RBI Master Directions on Payment Aggregators – Cross Border (`PA-CB`, Oct 2023) — collection via RBI-authorised PA-CB / AD Category-I bank, export purpose code, and retention of **e-FIRA / FIRC** per order.
  - *Income-tax Act, 1961* (s. 44AA books of account, foreign-exchange realisation reconciliation, and Form 26AS / AIS matching).
  - *Information Technology Act, 2000* (s. 43A & SPDI Rules 2011 — active baseline) **AND** *Digital Personal Data Protection Act, 2023 (`DPDP Act`)* + **DPDP Rules, 2025 (`G.S.R. 846(E)`, notified 14 November 2025)**:
    - *Verified Phased Commencement:* Data Protection Board institutional rules commenced **14 Nov 2025**; Consent Manager registration (Rule 4) commences **13 Nov 2026**; core operational Data Fiduciary obligations (Rules 3, 5–16, 22–23: itemised notice, security safeguards, breach reporting to DPB + affected principals, erasure/retention, Grievance response within max 90 days) become **mandatory on 13 May 2027** (implemented ahead of schedule in our codebase!).
- **Consumer Rights & Refund Position:**
  - No statutory 14-day change-of-mind cooling-off period for digital downloads under CPA 2019, **but** any defect in digital files, deficiency in service, or unfair/misleading representation carries mandatory statutory refund/remedy rights (`Scenario #11` tested), supplemented by our additive 7-Day Fix-or-Refund Promise.
  - Pre-ticked boxes are banned and verified `0` across all pages.
- **Implemented in Code:** INR pricing, India Grievance Officer routing (`48-hour` acknowledgement + `30-day` resolution SLA enforced in `src/support/__init__.py`), IGST s. 2(6) 5-condition + LUT s. 16(3) engine (`src/tax/india_export_lut.py`), e-FIRA reference tracking (`orders.efira_firc_ref`), DPDP Act 2023 itemised notice + automated DSR deletion (`Scenario #15`), and `SUPP-IN` (explicitly never fabricating GSTIN/LUT numbers).
- **Unimplemented / Requires Professional Review:** Inserting real legal entity name, registered Indian street address, named Grievance Officer, Indian CA confirmation of GSTIN & annual Form GST RFD-11 LUT ARN, AD Category-I / PA-CB live merchant onboarding, and Indian advocate sign-off on `SUPP-IN`.
