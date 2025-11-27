import json
import re
from openai import OpenAI
from openai import APIError, AuthenticationError
from config import OPENAI_API_KEY
from app.session_store import session_context
from app.errors import OpenAIAuthError, OpenAIAPIError

if not OPENAI_API_KEY:
    # Détecte l'absence de clé au démarrage
    raise OpenAIAuthError("OPENAI_API_KEY manquant. Configurez la variable d'environnement ou le fichier .env.")

client = OpenAI(api_key=OPENAI_API_KEY)


def extract_org_id_from_response(text):
    match = re.search(r'organisation\s+".*?"\s*:\s*(\d+)', text)
    if match:
        org_id = match.group(1)
        session_context["organization_id"] = org_id
        print(f"✅ ID d'organisation détecté et sauvegardé : {org_id}")


def interpret_with_context(user_prompt, api_response_json):
    try:
        readable_data = json.dumps(api_response_json, indent=2, ensure_ascii=False)
        if len(readable_data) > 4000:
            readable_data = readable_data[:4000] + "\n... (données tronquées)"
    except Exception:
        readable_data = str(api_response_json)

    instruction = f"""
Tu es un assistant expert de Zoho Books. Voici une requête utilisateur et une réponse JSON d'API.

Requête : "{user_prompt}"

Réponse Zoho (JSON brut) :
{readable_data}

Analyse, résume les données, et donne une réponse claire, concise, orientée utilisateur (clients, projets, chiffres). Ne commente pas. Ne reformule pas la question.
"""

    messages = [
        {"role": "system", "content": "Tu es un assistant Zoho professionnel. Ne demande jamais à l'utilisateur de fournir un identifiant d'organisation. Tu peux supposer que l'organisation par défaut est toujours utilisée."},
        {"role": "user", "content": instruction}
    ]

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3,
            max_tokens=600
        )
        print("📝  GPT FORMATTER / Résumé de la réponse API :", response.choices[0].message.content.strip())
        print("🔍 GPT FORMATTER / Résumé de la réponse API :", repr(response.choices[0].message.content.strip()))
        extract_org_id_from_response(response.choices[0].message.content)
        return response.choices[0].message.content.strip()
    except AuthenticationError as e:
        raise OpenAIAuthError(f"Échec d'authentification OpenAI: {e}")
    except APIError as e:
        raise OpenAIAPIError(f"Erreur API OpenAI: {e}")
    except Exception as e:
        raise OpenAIAPIError(f"Erreur inattendue OpenAI: {e}")