

import sqlite3
import os
from datetime import datetime

DB_NAME = "link_history.db"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_NAME)

def init_db():
    """Inicializa o banco de dados e cria a tabela links se não existir."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                base_url TEXT NOT NULL,
                utm_url TEXT NOT NULL,
                short_url TEXT,
                qrcode_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    print("[DB] Banco inicializado e tabela 'links' pronta.")

def insert_link(base_url, utm_url, short_url=None, qrcode_path=None):
    """Insere um novo link no histórico."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO links (base_url, utm_url, short_url, qrcode_path, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            base_url,
            utm_url,
            short_url,
            qrcode_path,
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ))
        conn.commit()
    print(f"[DB] Novo link inserido: base_url={base_url}, utm_url={utm_url}")

def get_last_links(page=1, per_page=10):
    """Retorna os últimos links com suporte a paginação."""
    try:
        offset = (page - 1) * per_page
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, base_url, utm_url, short_url, qrcode_path, created_at
                FROM links
                ORDER BY created_at DESC, id DESC
                LIMIT ? OFFSET ?
            """, (per_page, offset))
            rows = cursor.fetchall()
        print(f"[DB] Listando os links (página {page}) com limite {per_page}.")
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"[DB] Erro ao listar links: {e}")
        return []

def clear_history():
    """Remove todos os registros do histórico de links."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM links")
        conn.commit()
    print("[DB] Histórico de links limpo.")


def delete_link(link_id):
    """Remove um link específico pelo ID."""
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM links WHERE id = ?", (link_id,))
            conn.commit()
        print(f"[DB] Link ID {link_id} excluído com sucesso.")
    except Exception as e:
        print(f"[DB] Erro ao excluir link {link_id}: {e}")
        raise