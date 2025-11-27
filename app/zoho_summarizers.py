import json

def summarize_zoho_response(data, intent):
    if intent == "profit_and_loss":
        summary = []
        for row in data.get("report", {}).get("data", []):
            name = row.get("name", "Inconnu")
            income = row.get("income", {}).get("amount", 0)
            expense = row.get("expense", {}).get("amount", 0)
            profit = income - expense
            summary.append(f"{name} : Profit = {profit:,} Ar (Revenus: {income:,}, Dépenses: {expense:,})")
        return "\n".join(summary)

    elif intent == "unpaid_clients":
        return "\n".join(
            f"{client['customer_name']} : {client['balance_due']} Ar"
            for client in data.get("contacts", [])
        )

    elif intent == "top_products":
        return "\n".join(
            f"{product['name']} : {product['sales']} unités vendues"
            for product in data.get("items", [])
        )
    
    elif intent == "project_margin":
        return "\n".join(
            f"{project['name']} : Marge = {project['margin']} Ar"
            for project in data.get("projects", [])
        )
    
    elif intent == "activity_summary":
        return "\n".join(
            f"{activity['name']} : Revenu = {activity['revenue']} Ar"
            for activity in data.get("activities", [])
        )
    
    elif intent == "cash_flow":
        return "\n".join(
            f"{flow['date']} : {flow['amount']} Ar"
            for flow in data.get("cash_flows", [])
        )
    
    elif intent == "explanation":
        prompt = data.get("prompt", "Aucune explication fournie.")
        api_response = data.get("api_response", {})
        if not prompt or not api_response:
            return "Aucune explication disponible."    

    else:
        return json.dumps(data, indent=2)
