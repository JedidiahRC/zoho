import requests
import json
from app.token_manager import get_access_token
from config import ORGANIZATION_ID
from app.session_store import session_context
from app.errors import ZohoAuthError, ZohoApiError

import json
import difflib

 # Token Zoho récupéré à l'appel, pas au chargement du module

with open("zoho_api_summary.json", "r", encoding="utf-8") as f:
    api_summary = json.load(f)

# def call_zoho_api(method, endpoint, params=None, body=None):
#     access_token = get_access_token()
#     url = f"https://www.zohoapis.com/books/v3{endpoint}"
#     headers = {
#         "Authorization": f"Zoho-oauthtoken {access_token}",
#         "Content-Type": "application/json"
#     }

#     if params is None:
#         params = {}
#     params["organization_id"] = ORGANIZATION_ID

#     print("📤 Appel API")
#     print("➡️ Méthode :", method)
#     print("➡️ URL :", url)
#     print("➡️ Params :", params)
#     print("➡️ Body :", json.dumps(body, indent=2) if body else "{}")

#     try:
#         if method.upper() == "GET":
#             response = requests.get(url, headers=headers, params=params)
#         elif method.upper() == "POST":
#             response = requests.post(url, headers=headers, params=params, json=body)
#         elif method.upper() == "PUT":
#             response = requests.put(url, headers=headers, params=params, json=body)
#         elif method.upper() == "DELETE":
#             response = requests.delete(url, headers=headers, params=params)
#         else:
#             raise ValueError(f"Méthode HTTP non supportée : {method}")

#         response.raise_for_status()
#         return response.json()

#     except requests.exceptions.HTTPError as e:
#         print("❌ Erreur API Zoho :", response.text)
#         raise Exception(f"Erreur API : {response.status_code} - {response.text}")
#     except Exception as e:
#         print("❌ Exception interne :", str(e))
#         raise



def call_zoho_api(method, endpoint, params=None, body=None):
    print("📤 Appel API Zoho")

    if params is None:
        params = {}

    # Priorité : config.py > session_context
    if "organization_id" not in params:
        if session_context.get("organization_id"):
            params["organization_id"] = session_context["organization_id"]
        else:
            params["organization_id"] = ORGANIZATION_ID
            print(f"📎 organization_id injecté depuis session_context : {params['organization_id']}")

    url = f"https://www.zohoapis.com/books/v3{endpoint}"
    access_token = get_access_token()
    headers = {
        "Authorization": f"Zoho-oauthtoken {access_token}",
        "Content-Type": "application/json"
    }

    print("➡️ URL :", url)
    print("➡️ Méthode :", method.upper())
    print("➡️ Params :", params)
    print("➡️ Body :", json.dumps(body, indent=2) if body else "{}")

    try:
        if method.lower() == "get":
            response = requests.get(url, headers=headers, params=params)
        elif method.lower() == "post":
            response = requests.post(url, headers=headers, params=params, json=body)
        elif method.lower() == "put":
            response = requests.put(url, headers=headers, params=params, json=body)
        elif method.lower() == "delete":
            response = requests.delete(url, headers=headers, params=params)
        else:
            raise ValueError(f"Méthode HTTP non supportée : {method}")
        
        if response.status_code == 401:
            raise ZohoAuthError("Token Zoho invalide ou expiré.")
        response.raise_for_status()
        return response.json()

    except requests.exceptions.HTTPError:
        print("❌ Erreur API Zoho :", response.text)
        raise ZohoApiError(f"Erreur API Zoho: {response.status_code} - {response.text}")
    except ZohoAuthError:
        raise
    except Exception as e:
        print("❌ Exception interne :", str(e))
        raise ZohoApiError(str(e))



def find_best_endpoint(user_prompt):
    matches = []
    for path, methods in api_summary.get("paths", {}).items():
        for method, meta in methods.items():
            if isinstance(meta, dict):
                text = meta.get("summary", "") + " " + meta.get("description", "")
                score = difflib.SequenceMatcher(None, user_prompt.lower(), text.lower()).ratio()
                matches.append((score, method, path, meta))

    matches.sort(reverse=True)
    if matches:
        best = matches[0]
        return best[1], best[2], best[3]  # method, path, meta
    return None, None, None

def call_dynamic_zoho(method, path):
    url = f"https://www.zohoapis.com/books/v3{path}"
    access_token = get_access_token()
    headers = {
        "Authorization": f"Zoho-oauthtoken {access_token}",
        "Content-Type": "application/json"
    }

    params = { "organization_id": ORGANIZATION_ID }

    if method.lower() == "get":
        response = requests.get(url, headers=headers, params=params)
    elif method.lower() == "post":
        response = requests.post(url, headers=headers, params=params)
    else:
        raise ValueError(f"Méthode HTTP non prise en charge : {method}")
    
    return response.json()
