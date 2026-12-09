"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from envios.config import RUTA_MODELO
from envios.data.features import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str

@lru_cache(maxsize=1)
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    
    if not ruta.exists():
        raise FileNotFoundError("Modelo inexistente: genéralo con uv run entrenar")
        
    payload = joblib.load(ruta)

    if not isinstance(payload, dict):
        raise ModeloIncompatible("El payload no es un diccionario")
    if set(payload.keys()) != CLAVES_PAYLOAD:
        raise ModeloIncompatible(f"Las claves del diccionario no coinciden con {CLAVES_PAYLOAD}")
    if list(payload["variables"]) != VARIABLES:
        raise ModeloIncompatible(
            f"Las variables presentes en el payload no coinciden con las esperadas: {VARIABLES}"
            )

    return ModeloCargado(
        modelo=payload["modelo"],
        version=payload["version"]
    )
