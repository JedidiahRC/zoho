import spacy
nlp = spacy.load("fr_core_news_md")

INTENT_PATTERNS = {
    "profit_and_loss": ["profit", "perte", "résultat", "P&L", "bénéfice"],
    "unpaid_clients": ["clients débiteurs", "impayés", "factures en attente"],
    "unpaid_invoices": ["factures impayées", "factures en attente"],
    "unpaid_projects": ["projets impayés", "projets en attente de paiement"],
    "top_products": ["meilleures ventes", "produits les plus vendus"],
    "project_margin": ["marge projet", "rentabilité projet"],
    "activity_summary": ["revenu activité", "résumé activité"],
    "cash_flow": ["trésorerie", "flux de trésorerie", "cash flow"],
    "explanation": ["expliquer", "détailler", "analyse"],
}

def detect_intent(text):
    doc = nlp(text.lower())
    for intent, keywords in INTENT_PATTERNS.items():
        if any(kw in text for kw in keywords):
            return intent
    return "unknown"

