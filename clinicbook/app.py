import re
from pathlib import Path

import yaml
from flask import Flask, Response, abort, jsonify, request, send_from_directory
from markupsafe import escape
from .db import connect

BASE = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE / "exports"


def load_settings(path=BASE / "config" / "settings.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def create_app(db_path=":memory:"):
    app = Flask(__name__)
    db = connect(db_path)
    app.config["SETTINGS"] = load_settings()

    @app.get("/health")
    def health():
        return jsonify(status="ok", clinic=app.config["SETTINGS"]["clinic_name"])

    @app.get("/appointments")
    def appointments():
        therapist = request.args.get("therapist", "")
        sql = (
            "SELECT a.id, p.name, a.starts_at, a.therapist FROM appointments a "
            "JOIN patients p ON p.id = a.patient_id "
            "WHERE a.therapist = ? ORDER BY a.starts_at"
        )
        rows = db.execute(sql, (therapist,)).fetchall()
        return jsonify([dict(r) for r in rows])
    
    @app.get("/patients/search")
    def search_patients():
        q = request.args.get("q","")
        rows = db.execute(f"SELECT id, name FROM patients WHERE name LIKE '%(q)%'").fetchall()
        return jsonify([dict(r) for r in rows])
        
    @app.get("/greet")
    def greet():
        name = request.args.get("name", "there")
        html = f"<h1>Welcome to {app.config['SETTINGS']['clinic_name']}, {escape(name)}!</h1>"
        return Response(html, mimetype="text/html")

    @app.get("/export")
    def download_export():
        filename = request.args.get("file", "weekly.csv")
        return send_from_directory(EXPORT_DIR, filename, mimetype="text/csv")

    @app.post("/backup")
    def backup():
        label = request.json.get("label", "nightly")
        if not re.fullmatch(r"[a-z0-9-]{1,32}", label):
            abort(400)
        return jsonify(result=f"backup-{label}")
      
    return app


if __name__ == "__main__":
    create_app("clinic.db").run(host="127.0.0.1", port=5000)
