import pytest
from src.core.ttc_calculator import calculate_ttc
from src.web.app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        client.post('/api/logs/clear')
        yield client
        client.post('/api/logs/clear')


def test_bugfix_boolean_rejected_in_api(client):
    """Memastikan Bug #1 teratasi: input boolean ditolak dengan HTTP 400."""
    res1 = client.post('/api/simulate', json={"speed": True, "distance": 120})
    assert res1.status_code == 400
    assert res1.get_json()["success"] is False

    res2 = client.post('/api/simulate', json={"speed": 10, "distance": False})
    assert res2.status_code == 400
    assert res2.get_json()["success"] is False


def test_bugfix_out_of_range_buzzer_label(client):
    """Memastikan Bug #2 teratasi: jarak > 500 cm menghasilkan label buzzer OUT OF RANGE."""
    res = client.post('/api/simulate', json={"speed": 10, "distance": 600})
    data = res.get_json()
    assert res.status_code == 200
    assert data["status"] == "OUT_OF_RANGE"
    assert data["buzzer"] == "0 Hz (OUT OF RANGE)"
    assert data["ttc_seconds"] is None


def test_feature_ttc_calculation_and_warning(client):
    """Menguji fitur baru Time-to-Collision (TTC) pada modul core dan REST API."""
    # Jarak 200 cm (2m), kecepatan 7.2 km/h (2 m/s) -> TTC = 1.0 detik (ttc_warning=True)
    assert calculate_ttc(200, 7.2) == 1.0
    assert calculate_ttc(200, 0) is None

    res = client.post('/api/simulate', json={"speed": 7.2, "distance": 200})
    data = res.get_json()
    assert res.status_code == 200
    assert data["ttc_seconds"] == 1.0
    assert data["ttc_warning"] is True