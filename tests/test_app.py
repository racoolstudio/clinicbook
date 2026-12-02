import pytest

from clinicbook.app import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json["clinic"] == "Maple Street Physio"


def test_appointments_by_therapist(client):
    r = client.get("/appointments?therapist=Okafor")
    assert [a["name"] for a in r.json] == ["Ava Thompson", "Noah Singh", "Ava Thompson"]


def test_greet(client):
    assert b"Mia" in client.get("/greet?name=Mia").data


def test_export_download(client):
    r = client.get("/export?file=weekly.csv")
    assert r.status_code == 200
    assert b"Okafor,3" in r.data


def test_backup(client):
    r = client.post("/backup", json={"label": "nightly"})
    assert r.json["result"] == "backup-nightly"

def test_sql_injection_returns_nothing(client):
    r = client.get("/appointments?therapist=x' OR '1'='1")
    assert r.json == []

def test_greet_escapes_html(client):
    r = client.get("/greet?name=<script>alert(1)</script>")
    assert b"<script>" not in r.data

def test_export_blocks_path_traversal(client):
    assert client.get("/export?file=../config/settings.yaml").status_code == 404

def test_backup_rejects_shell_characters(client):
    assert client.post("/backup", json={"label": "x; rm -rf /"}).status_code == 400
