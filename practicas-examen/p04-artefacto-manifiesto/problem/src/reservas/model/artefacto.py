"""Artefacto del modelo: una carpeta con model.joblib + manifest.json (TU).

El manifiesto describe el modelo (version, variables, metricas, version de
sklearn) para poder comprobar, ANTES de predecir, que el artefacto corresponde
con el codigo que lo va a usar.

    models/cancelacion/
      model.joblib
      manifest.json
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import sklearn
from pydantic import BaseModel

from reservas.config import RUTA_ARTEFACTO, VERSION_MODELO
from reservas.data.features import VARIABLES

NOMBRE_MODELO = "model.joblib"
NOMBRE_MANIFIESTO = "manifest.json"


class ArtefactoIncompatible(ValueError):
    """El artefacto existe pero no corresponde con el codigo actual (HECHO)."""


class Manifiesto(BaseModel):
    """Contenido de manifest.json."""

    # TODO 1: los 5 campos del manifiesto (ver tabla del enunciado) con su tipo:
    #   version_modelo, fecha_entrenamiento (datetime), variables (lista de str),
    #   metricas (diccionario de str a float) y version_sklearn.
    #   Pydantic convertira la fecha ISO del JSON en datetime al leerlo.
    #   Comprobacion: tests/test_artefacto.py::test_manifiesto_*
    version_modelo: str
    fecha_entrenamiento: datetime
    variables: list[str]
    metricas: dict[str, float]
    version_sklearn: str


@dataclass(frozen=True)
class Artefacto:
    """Modelo cargado junto con su manifiesto (HECHO)."""

    modelo: Any
    manifiesto: Manifiesto


def guardar_artefacto(
    modelo, metricas: dict, carpeta: Path = RUTA_ARTEFACTO, version: str = VERSION_MODELO
) -> Path:
    """Guarda model.joblib y manifest.json en `carpeta` y devuelve la carpeta."""
    # TODO 2: crea la carpeta (con sus padres), guarda el modelo con joblib y
    #   escribe el manifiesto. La fecha es datetime.now(timezone.utc), las
    #   variables son VARIABLES y la version de sklearn es sklearn.__version__.
    #   Construye un Manifiesto y escribelo con model_dump_json(indent=2):
    #   asi el fichero siempre cumple el contrato.
    #   Comprobacion: tests/test_artefacto.py::test_guardar_* y test_contenido_del_manifiesto
    carpeta.mkdir(parents=True, exist_ok=True)

    joblib.dump(modelo, carpeta/NOMBRE_MODELO)
    manifiesto = Manifiesto(
        version_modelo=version,
        fecha_entrenamiento=datetime.now(timezone.utc),
        variables=list(VARIABLES),
        metricas=metricas,
        version_sklearn=sklearn.__version__,
    )
    (carpeta/NOMBRE_MANIFIESTO).write_text(
        manifiesto.model_dump_json(indent=2),encoding="utf-8"
    )
    return carpeta


def leer_manifiesto(carpeta: Path = RUTA_ARTEFACTO) -> Manifiesto:
    """Lee y valida manifest.json."""
    # TODO 3: si el fichero no existe, FileNotFoundError con un mensaje que diga
    #   como generarlo ("uv run entrenar"). Si existe, validalo con
    #   Manifiesto.model_validate_json (un manifiesto incompleto debe fallar
    #   con ValidationError, no mas tarde con un KeyError).
    #   Comprobacion: tests/test_artefacto.py::test_leer_manifiesto_*
    ruta = carpeta/NOMBRE_MANIFIESTO
    if not ruta.exists():
        raise FileNotFoundError(f"No existe el manifiesto, ejecuta uv run entrenar")
    return Manifiesto.model_validate_json(ruta.read_text(encoding="utf-8"))

def cargar_artefacto(carpeta: Path = RUTA_ARTEFACTO) -> Artefacto:
    """Lee el manifiesto, comprueba que es compatible y carga el modelo."""
    # TODO 4: en este orden:
    #   1) lee el manifiesto;
    #   2) si sus variables no son exactamente VARIABLES (mismo orden), lanza
    #      ArtefactoIncompatible explicando la diferencia;
    #   3) si falta model.joblib, FileNotFoundError ("uv run entrenar");
    #   4) devuelve Artefacto(modelo=..., manifiesto=...).
    #   Comprobacion: tests/test_artefacto.py::test_ida_y_vuelta_* y test_cargar_*
    manifiesto = leer_manifiesto(carpeta)
    if manifiesto.variables != list(VARIABLES):
        raise ArtefactoIncompatible("Las variables del artefacto no coinciden con las del codigo")
    ruta_modelo = carpeta/NOMBRE_MODELO
    if not ruta_modelo.exists():
        raise FileNotFoundError(f"No existe el modelo, ejecuta uv run entrenar")
    return Artefacto(modelo=joblib.load(ruta_modelo), manifiesto=manifiesto)