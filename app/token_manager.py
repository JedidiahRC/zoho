import requests
import time
from config import CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN
from app.errors import ConfigError, ZohoAuthError

_cached_token = None
_token_expiry = 0

def refresh_access_token():
     global _cached_token, _token_expiry

     print("🔄 Rafraîchissement du token Zoho...")

     if not CLIENT_ID or not CLIENT_SECRET:
         raise ConfigError("CLIENT_ID ou CLIENT_SECRET manquant dans la configuration.")
     if not REFRESH_TOKEN:
         raise ZohoAuthError("REFRESH_TOKEN manquant pour Zoho.")

     url = "https://accounts.zoho.com/oauth/v2/token"
     data = {
         "refresh_token": REFRESH_TOKEN,
         "client_id": CLIENT_ID,
         "client_secret": CLIENT_SECRET,
         "grant_type": "refresh_token"
     }

     print("🔐 Requête de token...")
     print("➡️ URL :", url)
     print("➡️ Données envoyées :", data)

     try:
         response = requests.post(url, data=data)
         print("📥 Réponse brute :", response.text)
         # Ne lève pas avant de parser pour distinguer 4xx
         result = response.json()

         if response.status_code == 401 or "error" in result:
             # Erreurs d'authentification Zoho
             message = result.get("error", result)
             raise ZohoAuthError(f"Échec d'authentification Zoho: {message}")

         response.raise_for_status()

         _cached_token = result["access_token"]
         _token_expiry = time.time() + int(result.get("expires_in", 3600)) - 60
         print("✅ Nouveau token reçu. Expire dans", result.get("expires_in"), "sec")

         return _cached_token

     except ZohoAuthError:
         raise
     except requests.exceptions.RequestException as e:
         raise ZohoAuthError(f"Erreur de connexion au service d'authentification Zoho: {e}")
     except Exception as e:
         raise ZohoAuthError(f"Erreur inattendue lors du rafraîchissement du token Zoho: {e}")


def get_access_token():
     global _cached_token, _token_expiry

     now = time.time()
     if _cached_token is None or now >= _token_expiry:
         return refresh_access_token()
     return _cached_token
