import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.state import app_state, Driver

# Initialisation du client de test natif de FastAPI
client = TestClient(app)

def test_soap_endpoint_driver_active():
    # On s'assure que le chauffeur de test est présent dans le State
    app_state.drivers["driver-test"] = Driver(
        driver_id="driver-test", name="Chauffeur Test", lat=48.0, lng=2.0
    )

    # Enveloppe SOAP de test
    soap_payload = """<?xml version="1.0" encoding="utf-8"?>
    <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
       <soapenv:Body>
          <web:GetDriverStatus>
             <driverId>driver-test</driverId>
          </web:GetDriverStatus>
       </soapenv:Body>
    </soapenv:Envelope>"""

    # Envoi de la requête POST SOAP
    response = client.post("/soap", content=soap_payload, headers={"Content-Type": "text/xml"})

    assert response.status_code == 200
    assert "text/xml" in response.headers["content-type"]
    assert "<web:status>ACTIVE</web:status>" in response.text

def test_rest_ingestion_updates_state():
    # Envoi d'une nouvelle position via l'API REST
    payload = {"lat": 45.1234, "lng": 5.5678}
    response = client.post("/api/v1/drivers/driver-new/location", json=payload)

    assert response.status_code == 200
    assert response.json()["success"] is True

    # Vérification que le dictionnaire mémoire globale a bien été mis à jour
    assert "driver-new" in app_state.drivers
    assert app_state.drivers["driver-new"].lat == 45.1234