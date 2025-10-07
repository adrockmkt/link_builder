from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from urllib.parse import urlencode
import qrcode
import base64
from io import BytesIO
import csv
from datetime import datetime

app = Flask(__name__)
CORS(app)  # allow cross-origin requests (needed for ngrok/testing)

# Initialize the database and create table if not exists
try:
    from app.database.db import init_db
    init_db()
except Exception as e:
    import traceback
    print("Erro ao inicializar o banco de dados:", str(e))
    print(traceback.format_exc())

@app.route("/create-utm", methods=["POST", "GET"])
def create_utm():
    # For quick health-checks from browser or ngrok, support GET
    if request.method == "GET":
        return jsonify({"status": "ok", "message": "Create UTM endpoint (POST)"}), 200

    # Log headers and raw body to help debug 403/empty responses when using ngrok
    print("Incoming request headers:", dict(request.headers))
    try:
        data = request.get_json(force=True, silent=True)
    except Exception as e:
        data = None
    print("Incoming request JSON/body:", data)

    if not data:
        return jsonify({"error": "Missing or invalid JSON payload"}), 400

    base_url = data.get("url")
    if not base_url:
        return jsonify({"error": "Missing 'url' in payload"}), 400

    utm_params = {
        "utm_source": data.get("utm_source"),
        "utm_medium": data.get("utm_medium"),
        "utm_campaign": data.get("utm_campaign"),
        "utm_term": data.get("utm_term"),
        "utm_content": data.get("utm_content")
    }

    # Remove empty params and build final URL
    clean_params = {k: v for k, v in utm_params.items() if v}
    full_url = f"{base_url}"
    if clean_params:
        full_url = f"{base_url}?{urlencode(clean_params)}"

    import csv
    from datetime import datetime

    log_data = {
        'timestamp': datetime.now().isoformat(),
        'base_url': base_url,
        'utm_source': utm_params.get("utm_source"),
        'utm_medium': utm_params.get("utm_medium"),
        'utm_campaign': utm_params.get("utm_campaign"),
        'utm_term': utm_params.get("utm_term"),
        'utm_content': utm_params.get("utm_content"),
        'utm_link': full_url
    }

    with open('logs.csv', 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['timestamp', 'base_url', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'utm_link']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if csvfile.tell() == 0:
            writer.writeheader()

        writer.writerow(log_data)

    # Encurtar URL com TinyURL (desativado temporariamente para teste)
    try:
        short_url = full_url  # Usar URL completa enquanto TinyURL está com problema
    except Exception as e:
        print("Erro ao encurtar URL:", e)
        return jsonify({"status": "error", "message": "Erro ao encurtar URL"}), 500

    # Gerar QR Code da short_url
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(short_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buffered = BytesIO()
        img.save(buffered, "PNG")
        qr_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
        qr_data_url = f"data:image/png;base64,{qr_base64}"
    except Exception as e:
        import traceback
        print("Error generating QR:", str(e))
        print(traceback.format_exc())
        traceback.print_exc()
        return jsonify({"error": "Erro ao gerar QR Code", "details": str(e)}), 500

    return jsonify({
        "utm_url": full_url,
        "short_url": short_url,
        "qrcode": qr_data_url
    }), 200



# Novo endpoint: página inicial com formulário HTML e POST handler
@app.route("/", methods=["GET"])
def home():
    return '''
    <html>
    <head><title>Ad Rock UTM Builder</title></head>
    <body>
    <h2>Gerador de Link com UTM e QR Code</h2>
    <form method="POST" action="/create-utm-form">
        URL base: <input type="text" name="url"><br>
        utm_source: <input type="text" name="utm_source"><br>
        utm_medium: <input type="text" name="utm_medium"><br>
        utm_campaign: <input type="text" name="utm_campaign"><br>
        utm_term: <input type="text" name="utm_term"><br>
        utm_content: <input type="text" name="utm_content"><br>
        <input type="submit" value="Gerar Link">
    </form>
    </body>
    </html>
    '''

@app.route("/create-utm-form", methods=["POST"])
def create_utm_form():
    from flask import redirect
    form_data = request.form
    json_data = {
        "url": form_data.get("url"),
        "utm_source": form_data.get("utm_source"),
        "utm_medium": form_data.get("utm_medium"),
        "utm_campaign": form_data.get("utm_campaign"),
        "utm_term": form_data.get("utm_term"),
        "utm_content": form_data.get("utm_content")
    }
    import requests
    try:
        response = requests.post("http://localhost:8000/create-utm", json=json_data)
        result = response.json()
        return f'''
            <h3>Link Gerado:</h3>
            <p><a href="{result['utm_url']}" target="_blank">{result['utm_url']}</a></p>
            <button onclick="copyLink()">Copiar Link</button>
            <script>
              function copyLink() {{
                const link = document.querySelector("a").href;
                navigator.clipboard.writeText(link).then(function() {{
                  alert("Link copiado para a área de transferência!");
                }}, function(err) {{
                  alert("Erro ao copiar o link: " + err);
                }});
              }}
            </script>
            <h3>QR Code:</h3>
            <img src="{result['qrcode']}" />
            <br>
            <a href="{result['qrcode']}" download="qrcode.png">
              <button>Baixar QR Code</button>
            </a>
            <br><a href="/">Voltar</a>
        '''
    except Exception as e:
        return f"<p>Erro ao processar: {str(e)}</p><a href='/'>Voltar</a>"


# Endpoint para exportar logs como CSV
@app.route("/export-logs", methods=["GET"])
def export_logs():
    try:
        with open('logs.csv', 'r', encoding='utf-8') as csvfile:
            return csvfile.read(), 200, {
                'Content-Type': 'text/csv',
                'Content-Disposition': 'attachment; filename="logs.csv"'
            }
    except FileNotFoundError:
        return jsonify({"error": "Arquivo de log não encontrado."}), 404
    except Exception as e:
        return jsonify({"error": "Erro ao ler arquivo de log.", "details": str(e)}), 500

# Endpoint para exportar logs em formato JSON
@app.route("/export-logs-json", methods=["GET"])
def export_logs_json():
    try:
        with open('logs.csv', 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            logs = list(reader)
            return jsonify(logs), 200
    except FileNotFoundError:
        return jsonify({"error": "Arquivo de log não encontrado."}), 404
    except Exception as e:
        return jsonify({"error": "Erro ao ler arquivo de log.", "details": str(e)}), 500

if __name__ == "__main__":
    # Listen on all interfaces so ngrok can forward to this machine.
    app.run(debug=True, port=8000, host="0.0.0.0")