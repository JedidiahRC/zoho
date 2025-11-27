from app.zoho_api import call_zoho_api

def test_contacts():
    try:
        result = call_zoho_api(
            method="GET",
            endpoint="/contacts",
            params={"per_page": 5}
        )
        print("✅ Résultat API /contacts :")
        print(result)

    except Exception as e:
        print("❌ Erreur lors de l'appel API :", str(e))

if __name__ == "__main__":
    test_contacts()
