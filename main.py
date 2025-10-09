from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import requests
from urllib.parse import urlencode
import qrcode
import base64
from io import BytesIO
import csv
from datetime import datetime
from database import init_db, insert_link, get_last_links, clear_history
from database import delete_link
import os

# Criação do app Flask deve ser antes de qualquer definição de rota
app = Flask(__name__)
CORS(app)

# Rotas para servir o plugin e o OpenAPI
@app.route("/.well-known/ai-plugin.json")
def serve_manifest():
    return send_from_directory(os.path.dirname(__file__), "ai-plugin.json", mimetype="application/json")

@app.route("/openapi.yaml")
def serve_openapi():
    return send_from_directory(os.path.dirname(__file__), "openapi.yaml", mimetype="text/yaml")

# Initialize the database and create table if not exists
try:
    init_db()
    print("Banco de dados inicializado com sucesso.")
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
        qrcode_path = qr_data_url
    except Exception as e:
        import traceback
        print("Error generating QR:", str(e))
        print(traceback.format_exc())
        traceback.print_exc()
        return jsonify({"error": "Erro ao gerar QR Code", "details": str(e)}), 500

    try:
        insert_link(base_url, full_url, short_url, qrcode_path)
    except Exception as e:
        print("Erro ao inserir link no banco de dados:", str(e))

    return jsonify({
        "utm_url": full_url,
        "short_url": short_url,
        "qrcode": qr_data_url
    }), 200



@app.route("/", methods=["GET"])
def home():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
        links = get_last_links(page=page, per_page=per_page)
        from database import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), MAX(created_at) FROM links")
        row = cursor.fetchone()
        total_links = row[0] if row else 0
        last_created = row[1] if row and row[1] else None
        conn.close()
        return render_template("index.html", links=links, page=page, per_page=per_page, total_links=total_links, last_created=last_created)
    except Exception as e:
        print(f"[home] Erro ao carregar a página inicial: {e}")
        return jsonify({"error": "Erro ao carregar a página inicial."}), 500

@app.route("/create-utm-form", methods=["POST"])
def create_utm_form():
    try:
        # Força leitura correta do JSON vindo do fetch()
        data = request.get_json(force=True)
        print("📥 Dados recebidos do formulário:", data)

        base_url = data.get("url", "").strip()
        utm_source = data.get("utm_source", "").strip()
        utm_medium = data.get("utm_medium", "").strip()
        utm_campaign = data.get("utm_campaign", "").strip()
        utm_term = data.get("utm_term", "").strip()
        utm_content = data.get("utm_content", "").strip()

        if not base_url:
            return jsonify({"error": "A URL base é obrigatória."}), 400
        if not base_url.startswith(("http://", "https://")):
            return jsonify({"error": "A URL base deve começar com http ou https."}), 400

        from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
        parsed = urlparse(base_url)
        query = dict(parse_qsl(parsed.query, keep_blank_values=True))

        # Adiciona UTM params
        if utm_source:
            query["utm_source"] = utm_source
        if utm_medium:
            query["utm_medium"] = utm_medium
        if utm_campaign:
            query["utm_campaign"] = utm_campaign
        if utm_term:
            query["utm_term"] = utm_term
        if utm_content:
            query["utm_content"] = utm_content

        new_query = urlencode(query, doseq=True)
        utm_url = urlunparse(parsed._replace(query=new_query))

        # Gera QR code
        import io, base64, qrcode
        img = qrcode.make(utm_url)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        qrcode_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        qrcode_data_uri = f"data:image/png;base64,{qrcode_b64}"

        # Salva no banco
        from database import insert_link
        insert_link(base_url, utm_url, utm_url, qrcode_data_uri)
        print("[create_utm_form] Inserido no banco com sucesso.")

        return jsonify({
            "utm_url": utm_url,
            "short_url": utm_url,
            "qrcode": qrcode_data_uri
        }), 200

    except Exception as e:
        print(f"[create_utm_form] Erro inesperado: {e}")
        return jsonify({"error": "erro_interno"}), 500


@app.route("/delete-link/<int:link_id>", methods=["DELETE"])
def delete_link_route(link_id):
    try:
        delete_link(link_id)
        return jsonify({"message": "Link excluído com sucesso."}), 200
    except Exception as e:
        print(f"[delete_link] Erro ao excluir link {link_id}: {e}")
        return jsonify({"error": "Erro ao excluir link.", "details": str(e)}), 500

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

@app.route("/history", methods=["GET"])
def history():
    try:
        links = get_last_links()
        return jsonify({"history": links}), 200
    except Exception as e:
        return jsonify({"error": "Erro ao obter histórico.", "details": str(e)}), 500

@app.route("/clear-history", methods=["DELETE"])
def clear_history_route():
    try:
        clear_history()
        return jsonify({"message": "Histórico limpo com sucesso."}), 200
    except Exception as e:
        return jsonify({"error": "Erro ao limpar histórico.", "details": str(e)}), 500

if __name__ == "__main__":
    import os
    os.environ["FLASK_DEBUG"] = "0"
    print("Servidor Flask iniciando na porta 8000...")
    app.run(debug=True, use_reloader=False, port=8011, host="0.0.0.0")