"""
Country-Aware Pre-Contract Checkout Disclosures & Unbundled Consent Builder
(`src/compliance/checkout_disclosure.py`).
Section 8 requirements:
  - Displays all 16 pre-contract items (product name, description, full contents, one-time classification,
    total price, applicable tax, currency, seller identity, payment terms, digital delivery info,
    technical requirements, Terms of Sale, Privacy Notice, withdrawal info, refund policy, support contact).
  - Never combines all consents into one pre-ticked checkbox.
  - Never makes optional marketing consent a condition of purchase.
  - Localises statutory pay-button & withdrawal-waiver labels for DE, FR, IT, NO, GE, and CA-QC.
"""
from __future__ import annotations

from typing import Any, Dict, List

from .compliance_versioning import build_version_envelope
from .consumer_rights import get_consumer_rights_profile
from .country_registry import get_country_config
from .digital_content_rules import get_digital_content_disclosures

LOCALISED_CHECKOUT_STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "pay_button": "Order with obligation to pay",
        "terms_consent": "I have read and agree to the Terms of Sale and Use and Personal-Use Licence, and I acknowledge the Privacy Notice.",
        "immediate_delivery_consent": "I expressly request immediate electronic delivery and access to the digital content before the end of any statutory cancellation period.",
        "withdrawal_loss_ack": "I acknowledge that once immediate electronic supply of the digital content begins, I lose my 14-day statutory right of withdrawal.",
        "marketing_opt_in": "Optional: Send me occasional styling tips and product updates by email (you can unsubscribe with one click at any time).",
    },
    "de": {
        "pay_button": "Zahlungspflichtig bestellen",
        "terms_consent": "Ich habe die Allgemeinen Geschäftsbedingungen (AGB) und die Lizenzbedingungen gelesen und stimme ihnen zu; die Datenschutzerklärung habe ich zur Kenntnis genommen.",
        "immediate_delivery_consent": "Ich verlange ausdrücklich, dass Sie vor Ablauf der 14-tägigen Widerrufsfrist mit der Ausführung des Vertrags über die digitalen Inhalte beginnen.",
        "withdrawal_loss_ack": "Mir ist bekannt und ich bestätige, dass ich mit Beginn der Ausführung des Vertrags mein gesetzliches 14-tägiges Widerrufsrecht verliere (§ 356 Abs. 5 BGB).",
        "marketing_opt_in": "Optional: Ich möchte gelegentlich Styling-Tipps und Produktneuigkeiten per E-Mail erhalten (jederzeit mit einem Klick abbestellbar).",
    },
    "fr": {
        "pay_button": "Commande avec obligation de paiement",
        "terms_consent": "J'ai lu et j'accepte les Conditions Générales de Vente et la Licence d'utilisation personnelle, et j'ai pris connaissance de la Politique de confidentialité.",
        "immediate_delivery_consent": "Je demande expressément l'exécution immédiate du contrat et la fourniture immédiate du contenu numérique avant l'expiration du délai légal de rétractation.",
        "withdrawal_loss_ack": "Je reconnais expressément qu'en donnant cet accord, je perds mon droit légal de rétractation de 14 jours dès le début de la fourniture du contenu numérique (Art. L221-28 13° du Code de la consommation).",
        "marketing_opt_in": "Facultatif : Je souhaite recevoir par courriel des conseils de style et actualités (désinscription en un clic à tout moment).",
    },
    "it": {
        "pay_button": "Ordine con obbligo di pagare",
        "terms_consent": "Ho letto e accetto le Condizioni Generali di Vendita e la Licenza d'uso personale e dichiaro di aver preso visione dell'Informativa sulla Privacy.",
        "immediate_delivery_consent": "Chiedo espressamente l'esecuzione immediata del contratto e la fornitura immediata del contenuto digitale prima della scadenza del periodo di recesso di 14 giorni.",
        "withdrawal_loss_ack": "Prendo atto e accetto che con l'inizio dell'esecuzione perderò il mio diritto legale di recesso di 14 giorni (Art. 59, comma 1, lett. o del Codice del Consumo).",
        "marketing_opt_in": "Facoltativo: Desidero ricevere via e-mail consigli di stile e aggiornamenti (disiscrizione con un clic in qualsiasi momento).",
    },
    "no": {
        "pay_button": "Bestill med betalingsplikt",
        "terms_consent": "Jeg har lest og godtar salgs- og bruksvilkårene samt lisensvilkårene, og jeg har gjort meg kjent med personvernerklæringen.",
        "immediate_delivery_consent": "Jeg ber uttrykkelig om at leveringen av det digitale innholdet starter umiddelbart før utløpet av angrefristen på 14 dager.",
        "withdrawal_loss_ack": "Jeg erkjenner at jeg mister den lovfestede angreretten på 14 dager når leveringen påbegynnes etter mitt uttrykkelige samtykke (angrerettloven § 22 bokstav c).",
        "marketing_opt_in": "Valgfritt: Send meg stiltips og oppdateringer på e-post (du kan melde deg av når som helst).",
    },
    "ka": {
        "pay_button": "შეკვეთა გადახდის ვალდებულებით (Order with obligation to pay)",
        "terms_consent": "გავეცანი და ვეთანხმები გაყიდვისა და გამოყენების პირობებს და პირადი სარგებლობის ლიცენზიას, ასევე გავეცანი კონფიდენციალურობის პოლიტიკას.",
        "immediate_delivery_consent": "გამოვხატავ წინასწარ თანხმობას, რომ ციფრული შინაარსის მოწოდება დაიწყოს დაუყოვნებლივ, 14-დღიანი უარის თქმის ვადის გასვლამდე.",
        "withdrawal_loss_ack": "ვაცნობიერებ და ვადასტურებ, რომ ციფრული შინაარსის მოწოდების დაწყებისთანავე ვკარგავ ხელშეკრულებაზე 14-დღიან უარის თქმის უფლებას (საქართველოს კანონი მომხმარებლის უფლებების დაცვის შესახებ, მუხლი 14).",
        "marketing_opt_in": "არასავალდებულო: მსურს ელფოსტით მივიღო სტილის რჩევები და სიახლეები (გამოწერის გაუქმება ნებისმიერ დროს).",
    },
}


def build_checkout_Context(
    billing_country: str,
    habitual_residence_country: str | None,
    billing_subdivision: str | None,
    preferred_language: str | None,
    sku: str,
    tax_quote: Dict[str, Any],
    seller_profile: Dict[str, Any],
    gate_row: Dict[str, Any],
) -> Dict[str, Any]:
    rights = get_consumer_rights_profile(billing_country, habitual_residence_country, billing_subdivision)
    jur = rights["jurisdiction"]
    lang = preferred_language if preferred_language in LOCALISED_CHECKOUT_STRINGS else jur["default_language"]
    if lang not in LOCALISED_CHECKOUT_STRINGS:
        lang = "en"
    strings = LOCALISED_CHECKOUT_STRINGS[lang]
    prot = jur["effective_protections"]

    consents: List[Dict[str, Any]] = [
        {
            "id": "terms_accepted",
            "required": True,
            "pre_ticked": False,
            "label": strings["terms_consent"],
        }
    ]
    if prot["requires_immediate_supply_consent"]:
        consents.append({
            "id": "immediate_delivery_consent",
            "required": True,
            "pre_ticked": False,
            "label": strings["immediate_delivery_consent"],
            "note": "Required only if you wish to unlock instant digital access during the 14-day statutory cooling-off period.",
        })
    if prot["requires_withdrawal_loss_ack"]:
        consents.append({
            "id": "withdrawal_loss_acknowledged",
            "required": True,
            "pre_ticked": False,
            "label": strings["withdrawal_loss_ack"],
        })

    # Optional marketing — NEVER required, NEVER pre-ticked
    consents.append({
        "id": "marketing_opt_in",
        "required": False,
        "pre_ticked": False,
        "label": strings["marketing_opt_in"],
    })

    consent_text_map = {c["id"]: c["label"] for c in consents}
    versions = build_version_envelope(jur["primary_consumer_law_country"], lang, consent_text_map)
    cfg = get_country_config(jur["primary_consumer_law_country"])

    product_title = (
        "2027 Glow-Up Kit — Gift Copy (Single-Recipient Personal Licence)"
        if sku == "gift_2027"
        else "2027 Glow-Up Kit — Personal Color & Capsule Styling System"
    )

    return {
        "sku": sku,
        "product_name": product_title,
        "purchase_classification": "One-time purchase · No subscription · No automatic renewal",
        "digital_content_disclosures": get_digital_content_disclosures(),
        "seller_identity": seller_profile,
        "jurisdiction": jur,
        "country_name": cfg["name"],
        "language": lang,
        "language_translation_status": "approved" if lang == "en" else "pending_qualified_legal_translation_signoff",
        "pay_button_label": strings["pay_button"],
        "pricing_and_tax": tax_quote,
        "consumer_rights": rights,
        "withdrawal_summary": (
            f"14-day statutory withdrawal right applies ({jur['primary_consumer_law_country']}). If you give separate express consent to immediate digital delivery and acknowledge losing the withdrawal right, your 14-day withdrawal right ends once digital supply begins. Mandatory digital-content conformity rights continue to apply."
            if prot["has_statutory_distance_cooling_off"]
            else f"No statutory 14-day no-fault distance withdrawal period applies in {jur['primary_consumer_law_country']}. Mandatory statutory conformity / consumer guarantees and our additive 7-Day Fix-or-Refund Promise apply."
        ),
        "refund_policy_summary": "7-Day Fix-or-Refund Promise (in addition to your mandatory statutory rights): if a download link fails or a file does not work as described within 7 days, we repair it promptly or refund in full. Voluntary change-of-mind requests after digital access are declined where legally permitted.",
        "consents": consents,
        "versions": versions,
        "country_launch_gate": {
            "launch_decision": gate_row.get("launch_decision", "awaiting_professional_review"),
            "purchasable_live": gate_row.get("launch_decision") == "approved_for_launch",
            "outstanding_actions": gate_row.get("outstanding_actions", []),
        },
    }


def validate_checkout_consents(checkout_ctx: Dict[str, Any], submitted: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    jur = checkout_ctx["jurisdiction"]
    if jur.get("subdivision_validation_error"):
        errors.append(jur["subdivision_validation_error"])
    for c in checkout_ctx["consents"]:
        cid = c["id"]
        val = submitted.get(cid)
        if c["required"] and val is not True:
            errors.append(f"Mandatory affirmative consent '{cid}' must be explicitly accepted.")
    return errors
