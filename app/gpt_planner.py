import json
import re
import os
from datetime import datetime, timedelta
from openai import OpenAI
from openai import APIError, AuthenticationError
from config import OPENAI_API_KEY
from app.errors import OpenAIAuthError, OpenAIAPIError

if not OPENAI_API_KEY:
    raise OpenAIAuthError("OPENAI_API_KEY manquant. Configurez la variable d'environnement ou le fichier .env.")

client = OpenAI(api_key=OPENAI_API_KEY)

# Charger les endpoints depuis zoho_api_summary.json
summary_path = os.path.join(os.path.dirname(__file__), "..", "zoho_api_summary.json")
with open(summary_path, "r", encoding="utf-8") as f:
    api_summary = json.load(f)

def summarize_api_endpoints(api_summary):
    summaries = []
    for path, methods in api_summary.get("paths", {}).items():
        for method, meta in methods.items():
            if isinstance(meta, dict):
                summary = meta.get("summary", "")
                desc = meta.get("description", "")
                summaries.append(f"- [{method.upper()}] {path} : {summary} | {desc}")
    return "\n".join(summaries)

endpoint_list = summarize_api_endpoints(api_summary)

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

Voici les endpoints disponibles :

{endpoint_list}

Contraintes :
- L'utilisateur n'a pas besoin de spécifier le nom ou l'ID d'organisation.
- Tu dois automatiquement générer des appels utilisant l'organisation configurée dans le système (organization_id est injecté par le backend).
- Toujours retourner des dates explicites AAAA-MM-JJ (pas de "today", "last_month", etc.)
- Le résultat doit être **uniquement un JSON valide**, sans explication, sans préfixe.
- Format obligatoire :
```json
{{
  "method": "GET",
  "path": "/exemple",
  "params": {{ }}
}}
```
- from_date = {from_date}, to_date = {to_date}
"""

def extract_and_sanitize_json(raw_response: str):
    try:
        parsed = json.loads(raw_response)
    except Exception:
        match = re.search(r"```json\s+(.*?)```", raw_response, re.DOTALL)
        if not match:
            brace_match = re.search(r"\{[\s\S]*\}", raw_response)
            if not brace_match:
                raise ValueError("Bloc JSON non trouvé dans la réponse GPT.")
            candidate = brace_match.group(0)
        else:
            candidate = match.group(1)
        candidate = re.sub(r"//.*", "", candidate)
        parsed = json.loads(candidate.strip())

    method = str(parsed.get("method", "GET")).strip().upper()
    path = str(parsed.get("path", "/")).strip()
    if not path.startswith("/"):
        path = "/" + path
    params = parsed.get("params") or {}
    if not isinstance(params, dict):
        params = {}
    return {"method": method, "path": path, "params": params}

def generate_api_plan(user_prompt):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user_prompt}
    ]

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3
        )

        content = response.choices[0].message.content.strip()
        print("📝 Contenu brut renvoyé par GPT :\n", content)
        print("🔍 Réponse brute de GPT-4o :", repr(content))

        try:
            parsed = extract_and_sanitize_json(content)
            return parsed["method"], parsed["path"], parsed.get("params", {})
        except Exception as e:
            raise OpenAIAPIError(f"Erreur dans la réponse GPT : {e}\nContenu :\n{content}")
    except AuthenticationError as e:
        raise OpenAIAuthError(f"Échec d'authentification OpenAI: {e}")
    except APIError as e:
        raise OpenAIAPIError(f"Erreur API OpenAI: {e}")
    except Exception as e:
        raise OpenAIAPIError(f"Erreur inattendue OpenAI: {e}")