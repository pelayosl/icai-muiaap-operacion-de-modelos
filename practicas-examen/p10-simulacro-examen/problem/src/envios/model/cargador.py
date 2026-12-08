"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from functools import lru_cache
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
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(
            f"No existe el modelo en {ruta}. Generalo con: uv run entrenar"
        )

    payload = joblib.load(ruta)
    if not isinstance(payload, dict) or set(payload.keys()) != CLAVES_PAYLOAD:
        raise ModeloIncompatible(
            f"El payload de {ruta} no es un dict con las claves {sorted(CLAVES_PAYLOAD)}. "
            "Reentrena con: uv run entrenar"
        )
    if list(payload["variables"]) != list(VARIABLES):
        raise ModeloIncompatible(
            f"Las variables del modelo {list(payload['variables'])} no coinciden con "
            f"las del codigo {list(VARIABLES)}. Reentrena con: uv run entrenar"
        )
    return ModeloCargado(modelo=payload["modelo"], version=payload["version"])
