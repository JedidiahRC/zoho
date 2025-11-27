from collections import defaultdict

def summarize_pnl_by_activity(api_response):
    """
    Extrait les bénéfices et pertes par activité à partir de données API.
    """
    summary = defaultdict(lambda: {"total_income": 0.0, "total_expense": 0.0})

    data_keys = [k for k in api_response if isinstance(api_response[k], list)]

    for key in data_keys:
        entries = api_response[key]
        for entry in entries:
            activity = entry.get("project_name") or entry.get("name") or "Activité inconnue"
            amount = float(entry.get("total", 0.0))
            status = entry.get("status", "").lower()

            if "paid" in status or "sent" in status or "closed" in status:
                summary[activity]["total_income"] += amount
            elif "expense" in key.lower() or "bill" in key.lower():
                summary[activity]["total_expense"] += amount

    lines = ["📊 Résumé des profits et pertes par activité :"]
    for activity, values in summary.items():
        profit = values["total_income"] - values["total_expense"]
        lines.append(f"- {activity} : +{values['total_income']:,.2f} -{values['total_expense']:,.2f} = **{profit:,.2f}**")

    return "\n".join(lines)
