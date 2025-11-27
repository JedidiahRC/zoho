import requests

url = "https://accounts.zoho.com/oauth/v2/token"

data = {
    "grant_type": "authorization_code",
    "client_id": "1000.2RUY0ORMC3WFZJ9WDR5738NIWDFLQO",
    "client_secret": "d570e812f3cdabab125d49b944f1886748cceb1b8a",
    "redirect_uri": "https://localhost/oauth/callback",
    "code": "1000.e0abc4d4af3e4a73409da3895f4c2736.68666cd65d74d4e71f82c756454cde1e&location=us&accounts-server=https%3A%2F%2Faccounts.zoho.com&"
}

response = requests.post(url, data=data)
print(response.json())
