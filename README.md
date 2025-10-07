# 🔗 Link Builder – Ad Rock Digital

Este projeto é uma API leve em Python/FastAPI para **geração automática de links com parâmetros UTM**, encurtamento via TinyURL e criação de **QR Codes prontos para uso**. Ideal para uso interno da Ad Rock ou como ferramenta white-label para clientes que precisam rastrear campanhas com precisão.

---

## ✨ Funcionalidades

- ✅ Construção de URL com parâmetros UTM
- ✅ Encurtamento automático (TinyURL por padrão)
- ✅ Geração de QR Code em base64 (PNG)
- ✅ Pronto para integração com o AgentKit da OpenAI ou interfaces web

---

## 🚀 Como usar

### 1. Instale as dependências

```bash
pip install -r requirements.txt
```

### 2. Rode localmente

```bash
uvicorn main:app --reload
```

A API será exposta em:  
`http://localhost:8000/create-utm`

---

## 📥 Payload de entrada (JSON)

```json
{
  "url": "https://adrock.com.br/parcerias",
  "utm_source": "newsletter",
  "utm_medium": "email",
  "utm_campaign": "parcerias-2025",
  "utm_term": "mid-campanha",
  "utm_content": "botao-topo"
}
```

---

## 📤 Resposta da API

```json
{
  "utm_url": "https://adrock.com.br/parcerias?utm_source=newsletter&utm_medium=email&utm_campaign=parcerias-2025&utm_term=mid-campanha&utm_content=botao-topo",
  "short_url": "https://tinyurl.com/abc123",
  "qrcode": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."
}
```

---

## 🛠️ Estrutura do projeto

```
link_builder/
├── main.py              # Código principal da API FastAPI
├── requirements.txt     # Dependências (FastAPI, qrcode, etc.)
├── README.md            # Este documento
├── utils.py             # Funções auxiliares para geração de links e QR Codes
├── .env                 # Variáveis de ambiente (ex: TOKEN encurtador)
├── logs/                # (Opcional) pasta para armazenar logs locais
```

---

## 📌 Próximos passos

- [ ] Salvar histórico de links em SQLite
- [ ] Adicionar autenticação por token
- [ ] Suporte a Bit.ly ou encurtador próprio
- [ ] Interface web simples (formulário + preview do QR Code)

---

## 🤝 Licença

Código aberto para uso interno ou personalização para clientes da **Ad Rock Digital Mkt**.  
Todos os direitos reservados © Rafael Marques Lins – 2025.

---

**Desenvolvido com 🧠 e 🔥 por [Ad Rock Digital Mkt](https://adrock.com.br)**