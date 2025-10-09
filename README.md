# > Última atualização: Outubro/2025
# 🔗 Link Builder – Ad Rock Digital

Este projeto é uma API leve em Python/Flask para **geração automática de links com parâmetros UTM**, encurtamento via TinyURL e criação de **QR Codes prontos para uso**. Ideal para uso interno da Ad Rock ou como ferramenta white-label para clientes que precisam rastrear campanhas com precisão.

📦 **Status:** Projeto finalizado e mantido apenas para referência interna.

A aplicação está hospedada no servidor da DigitalOcean, com proxy reverso via Nginx e suporte HTTPS completo.

---

## ✨ Funcionalidades

- ✅ Construção de URL com parâmetros UTM
- ✅ Encurtamento automático (TinyURL por padrão)
- ✅ Geração de QR Code em base64 (PNG)
- ✅ Pronto para integração com o GPT Actions (OpenAI Plugin Manifest) e interfaces web

---

## 🚀 Como usar

### 1. Acesse via URL pública

A API está disponível em:  
`https://linkbuilder.mobiledelivery.com.br/create-utm`

### 2. Teste com curl

```bash
curl -X POST https://linkbuilder.mobiledelivery.com.br/create-utm \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://adrock.com.br/parcerias",
    "utm_source": "newsletter",
    "utm_medium": "email",
    "utm_campaign": "parcerias-2025",
    "utm_term": "mid-campanha",
    "utm_content": "botao-topo"
  }'
```

### 3. Rode localmente

```bash
export FLASK_APP=main.py
flask run --port=8011
```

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

### 💾 Versão Online e Local

- **Produção:**  
  `https://linkbuilder.mobiledelivery.com.br`  
  Porta 8011 (Flask) – Proxy via Nginx com SSL ativo.

- **Local:**  
  Execute com:
  ```bash
  python main.py
  ```
  ou
  ```bash
  flask run --port=8011
  ```

---

## 🔧 Infraestrutura de Deploy

- **Flask**: Framework web utilizado para a API.
- **Nginx**: Proxy reverso configurado para rotear requisições HTTPS para o serviço Flask.
- **Certbot (SSL)**: Utilizado para provisionar e renovar certificados SSL, garantindo HTTPS completo.
- **Serviço Flask rodando na porta 8011**: Executado via `systemd` ou `nohup` para manter o serviço ativo em background.

---

## 🛠️ Estrutura do projeto

---

## 🧪 Testes Locais com Pytest

Os testes locais garantem a integridade dos endpoints da API sem a necessidade de um servidor ativo. Basta rodar o comando abaixo na raiz do projeto:

```bash
pytest -v
```

> **Nota:** Todos os testes atuais passam com sucesso.

```
link_builder/
├── main.py              # Código principal da API Flask
├── requirements.txt     # Dependências (Flask, qrcode, etc.)
├── README.md            # Este documento
├── utils.py             # Funções auxiliares para geração de links e QR Codes
├── .env                 # Variáveis de ambiente (ex: TOKEN encurtador)
├── logs/                # (Opcional) pasta para armazenar logs locais
```

---

## 📌 Próximos passos

O próximo passo será evoluir o sistema para um **Assistant** da OpenAI, capaz de:
- Receber comandos do usuário em linguagem natural, como: “Crie um link para campanha Black Friday com Google Ads e QR Code para Instagram.”
- Chamar automaticamente o endpoint Flask (`/create-utm`).
- Retornar o resultado formatado (URL + QR Code).

Essa evolução transformará o Link Builder em um middleware entre o usuário e o endpoint — mais simples que um Custom GPT e totalmente automatizado via API.

---

## 🤝 Licença

Código aberto para uso interno ou personalização para clientes da **Ad Rock Digital Mkt**.  
Todos os direitos reservados © Rafael Marques Lins – 2025.

Este repositório não receberá novas atualizações ou commits de código. O código permanece disponível apenas para consulta.

---

**Desenvolvido com 🧠 e 🔥 por [Ad Rock Digital Mkt](https://adrock.com.br)**

🌐 **URL de Produção:** [https://linkbuilder.mobiledelivery.com.br](https://linkbuilder.mobiledelivery.com.br)