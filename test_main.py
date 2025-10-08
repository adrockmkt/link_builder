# Os testes deste arquivo NÃO dependem de servidor ativo.
# Eles utilizam WSGITransport do httpx para rodar localmente com o Flask app.

# test_main.py

import httpx
from main import app

def test_create_utm_success():
    transport = httpx.WSGITransport(app=app)
    with httpx.Client(transport=transport, base_url="http://test") as client:
        payload = {
            "url": "https://adrock.com.br/",
            "utm_source": "newsletter",
            "utm_medium": "email",
            "utm_campaign": "lancamento-servico",
            "utm_term": "seo",
            "utm_content": "cta-botao"
        }
        response = client.post("/create-utm", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["utm_url"].startswith("https://adrock.com.br/")
        assert "utm_source=newsletter" in data["utm_url"]
        assert "short_url" in data
        assert "qrcode" in data
        assert data["qrcode"].startswith("data:image/png;base64")

def test_create_utm_missing_url():
    transport = httpx.WSGITransport(app=app)
    with httpx.Client(transport=transport, base_url="http://test") as client:
        payload = {"utm_source": "newsletter"}
        response = client.post("/create-utm", json=payload)
        assert response.status_code == 400