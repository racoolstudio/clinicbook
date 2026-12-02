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
