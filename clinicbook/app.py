import os
import subprocess
from pathlib import Path

import yaml
from flask import Flask, Response, jsonify, request

from .db import connect

BASE = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE / "exports"


def load_settings(path=BASE / "config" / "settings.yaml"):
    with open(path) as f:
        return yaml.load(f, Loader=yaml.Loader)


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
            f"WHERE a.therapist = '{therapist}' ORDER BY a.starts_at"
        )
        rows = db.execute(sql).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.get("/greet")
    def greet():
        name = request.args.get("name", "there")
        html = f"<h1>Welcome to {app.config['SETTINGS']['clinic_name']}, {name}!</h1>"
        return Response(html, mimetype="text/html")

    @app.get("/export")
    def download_export():
        filename = request.args.get("file", "weekly.csv")
        with open(os.path.join(EXPORT_DIR, filename)) as f:
            return Response(f.read(), mimetype="text/csv")

    @app.post("/backup")
    def backup():
        label = request.json.get("label", "nightly")
        out = subprocess.run(f"echo backup-{label}", shell=True, capture_output=True, text=True)
        return jsonify(result=out.stdout.strip())

    return app


if __name__ == "__main__":
    create_app("clinic.db").run(host="0.0.0.0", port=5000, debug=True)
