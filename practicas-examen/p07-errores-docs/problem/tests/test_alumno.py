"""Tests escritos por ti (TODO 4). Este es el unico fichero de tests que debes editar.

Tienes ejemplos de todo lo que necesitas en tests/test_errores.py y
tests/test_api.py.
"""
from fastapi.testclient import TestClient

import app.dependencies as dependencias
from app.main import app
from conftest import ModeloFalso
from reservas.model.artefacto import Artefacto, Manifiesto
from reservas.schemas import EJEMPLO_RESERVA

cliente = TestClient(app)


def test_alumno_503_si_falta_el_modelo(monkeypatch):
    # TODO 4a: con monkeypatch.setattr, sustituye dependencias.cargar_modelo
    #   por una funcion que lance FileNotFoundError. Despues haz POST /predict
    #   con EJEMPLO_RESERVA y comprueba el codigo 503 y el detail.
    def modelo_ausente():
        raise FileNotFoundError("models/cancelacion/manifest.json")

    monkeypatch.setattr(dependencias, "cargar_modelo", modelo_ausente)

    respuesta = cliente.post("/predict", json=EJEMPLO_RESERVA)

    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "Modelo no disponible"}


def test_alumno_el_ejemplo_de_docs_funciona():
    # TODO 4b: comprueba que el ejemplo que ve el usuario en /docs es valido.
    #   Sustituye la dependencia obtener_artefacto con app.dependency_overrides
    #   por un Artefacto con ModeloFalso(0.1) y un Manifiesto cualquiera, haz
    #   POST /predict con EJEMPLO_RESERVA y comprueba 200 y riesgo "bajo".
    #   Limpia los overrides al terminar (try/finally), aunque el test falle.
    manifiesto = Manifiesto(
        version_modelo="test",
        fecha_entrenamiento="2026-01-01T00:00:00Z",
        variables=[],
        metricas={},
        version_sklearn="-",
    )
    artefacto = Artefacto(modelo=ModeloFalso(0.1), manifiesto=manifiesto)

    app.dependency_overrides[dependencias.obtener_artefacto] = lambda: artefacto
    try:
        respuesta = cliente.post("/predict", json=EJEMPLO_RESERVA)

        assert respuesta.status_code == 200
        assert respuesta.json()["riesgo"] == "bajo"
    finally:
        app.dependency_overrides.clear()
