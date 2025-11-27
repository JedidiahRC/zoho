from app.session_store import session_context
from openai import OpenAI
import json
import re
import time
import os
from datetime import datetime, timedelta
from config import OPENAI_API_KEY
from app.summarizers import summarize_pnl_by_activity
from app.detect_user_intent import detect_user_intent

client = OpenAI(api_key=OPENAI_API_KEY)
conversation_history = []

# Charger le résumé des endpoints API
summary_path = os.path.join(os.path.dirname(__file__), "..", "zoho_api_summary.json")
with open(summary_path, "r", encoding="utf-8") as f:
    api_summary = json.load(f)

endpoint_list = ""
if isinstance(api_summary, dict):
    paths = api_summary.get("paths", {})
    for path, methods in paths.items():
        for method, details in methods.items():
            summary = ""
            if isinstance(details, list):
                for detail in details:
                    summary = detail.get("summary", "") if isinstance(detail, dict) else ""
            elif isinstance(details, dict):
                summary = details.get("summary", "") or details.get("description", "")
            endpoint_list += f"- [{method.upper()}] {path} : {summary}\n"

# Obtenir les dates du dernier mois
def get_last_month_dates():
    today = datetime.today()
    first_of_this_month = today.replace(day=1)
    last_month_end = first_of_this_month - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)
    return last_month_start.strftime("%Y-%m-%d"), last_month_end.strftime("%Y-%m-%d")

from_date, to_date = get_last_month_dates()

SYSTEM = f"""
Tu es un assistant intelligent connecté à l'API de Zoho Books.

Ton rôle est d'interpréter les instructions de l'utilisateur et de générer l'action correspondante.

Voici les paramètres API disponibles par module, ainsi que leurs arguments possibles:

{endpoint_list}

COMPORTEMENTS ATTENDUS :

- N'utilise pas de valeurs symboliques comme "today", "yesterday", "last_month", etc. Utilise toujours des dates explicites AAAA-MM-JJ.
- Retourne toujours des blocs JSON complets dans ```json ... ``` sans commentaire `//`.
- Si une analyse est demandée, récupère les données API nécessaires, puis déclenche une analyse plus tard.
- Ne demande jamais à l’utilisateur l’organisation_id ni le access_token.
- Sois strict et précis dans la structure du JSON généré.
- Si tu utilises `filter_by`, n’utilise pas `status` dans la même requête.

Tu peux utiliser les dates suivantes pour le mois dernier :
- from_date = {from_date}
- to_date = {to_date}

---

📦 FORMAT DE RÉPONSE ATTENDU :

1. Pour une requête simple :
```json
{{
  "mode": "api",
  "method": "GET|POST|PUT|DELETE",
  "endpoint": "/contacts",
  "params": {{ }},
  "body": {{ }}
}}
```
2. Pour une explication ou une analyse :
```json
{{
  "mode": "explanation",
  "text": "Réponse texte ici..."
}}
```
3. Pour une orchestration multi-étapes :
```json
{{
  "mode": "multi-step",
  "steps": [
    {{
      "name": "get_projects",
      "method": "GET",
      "endpoint": "/projects",
      "params": {{ "page": 1, "per_page": 200 }},
      "save_as": "project_ids",
      "save_key": "projects",
      "field": "project_id"
    }},
    {{
      "name": "get_invoices_by_project",
      "method": "GET",
      "endpoint": "/invoices",
      "params": {{
        "project_id": "$project_id",
        "from_date": "{from_date}",
        "to_date": "{to_date}"
      }},
      "loop_on": "project_ids",
      "save_key": "invoices"
    }}
  ]
}}
```
"""

def extract_and_sanitize_json(raw_response: str):
    match = re.search(r"```json\s+(.*?)```", raw_response, re.DOTALL)
    if not match:
        raise ValueError("Bloc JSON non trouvé dans la réponse GPT.")
    json_block = match.group(1)
    json_block = re.sub(r"//.*", "", json_block)
    json_block = "\n".join(line for line in json_block.splitlines() if line.strip())
    return json.loads(json_block)

def interpret_prompt(prompt):
    messages = [{"role": "system", "content": SYSTEM}] + conversation_history + [
        {"role": "user", "content": prompt}
    ]

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.4,
        )

        content = response.choices[0].message.content.strip()
        print("📝 Contenu brut renvoyé par GPT :\n", content)
        print("🔍 Réponse brute de GPT-4o :", repr(content))

        return extract_and_sanitize_json(content)

    except Exception as e:
        print("❌ Exception:", str(e))
        return {"mode": "explanation", "text": f"Erreur lors de l'interprétation : {str(e)}"}

def summarize_api_response(prompt, api_response):
    try:
        instruction = (
            "Voici la réponse d'une API Zoho Books appelée suite à cette instruction utilisateur :\n\n"
            f"Intructions : {prompt}\n\n"
            f"Réponse API brute :\n{json.dumps(api_response, indent=2)}\n\n"
            "Analyse et présente les informations importantes dans une réponse claire, professionnelle et concise."
        )

        messages = [
            {"role": "system", "content": "Tu es un assistant Zoho expert."},
            {"role": "user", "content": instruction}
        ]

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Erreur de résumé automatique : {str(e)}"


def extract_org_id_from_response(text):
    match = re.search(r'organisation\s+".*?"\s*:\s*(\d+)', text)
    if match:
        org_id = match.group(1)
        session_context["organization_id"] = org_id
        print(f"✅ ID d'organisation détecté et sauvegardé : {org_id}")

def interpret_with_context(prompt, api_response, batch_size=20):

    try:
        if not isinstance(api_response, dict):
            return "Réponse API invalide."

        # Détecter l’intention
        intent, gpt_instruction = detect_user_intent(prompt)
        print(f"🧠 Intention détectée : {intent}")

        # 🔸 Cas 1 : Traitement local direct (pas besoin de GPT)
        if intent == "P&L_by_activity":
            return summarize_pnl_by_activity(api_response)

        # 🔸 Cas 2 : Traitement par GPT (par défaut)
        data_keys = [k for k in api_response.keys() if isinstance(api_response[k], list)]
        if not data_keys:
            return "Aucune donnée exploitable trouvée dans la réponse API."

        all_results = []

        for key in data_keys:
            items = api_response[key]
            if not items:
                continue

            for i in range(0, len(items), batch_size):
                batch = items[i:i + batch_size]

                batch_prompt = [
                    {"role": "system", "content": "Tu es un expert Zoho Books. Donne une réponse synthétique, claire et utile."},
                    {"role": "user", "content": f"Instruction utilisateur : {prompt}"},
                    {"role": "assistant", "content": "Voici un sous-ensemble de la réponse API à analyser :\n" + json.dumps(batch, indent=2)},
                    {"role": "user", "content": gpt_instruction}
                ]

                for attempt in range(3):
                    try:
                        response = client.chat.completions.create(
                            model="gpt-4o",
                            messages=batch_prompt,
                            temperature=0.3,
                        )
                        all_results.append(response.choices[0].message.content.strip())
                        break
                    except Exception as e:
                        if "rate_limit" in str(e).lower():
                            time.sleep(2)
                        else:
                            all_results.append(f"Erreur sur le lot {i // batch_size + 1} : {str(e)}")
                            break
        extract_org_id_from_response(all_results)
        return "\n\n".join(all_results)

    except Exception as e:
        return f"Erreur globale d’analyse des données API : {str(e)}"
