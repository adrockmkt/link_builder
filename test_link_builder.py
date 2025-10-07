import requests

# Chave da OpenAI (substitua pelo valor real)
# openai_api_key = "SUA_CHAVE_AQUI"

# Endpoint local exposto via ngrok
endpoint = "http://localhost:8000/create-utm"

# Dados da campanha
payload = {
    "url": "https://adrock.com.br/blog",
    "utm_source": "newsletter",
    "utm_medium": "email",
    "utm_campaign": "teste-local",
    "utm_term": "openai",
    "utm_content": "cta-rodape"
}

response = requests.post(endpoint, json=payload)
print(f"Status code: {response.status_code}")
try:
    print("Resposta JSON:", response.json())
except ValueError:
    print("Resposta não é um JSON válido:", response.text)