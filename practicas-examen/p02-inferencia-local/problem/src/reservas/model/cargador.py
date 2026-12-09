"""Carga del modelo entrenado (TU)."""
from pathlib import Path

import joblib

from reservas.config import RUTA_MODELO
from functools import lru_cache

@lru_cache(maxsize=1)
def cargar_modelo(ruta: Path = RUTA_MODELO):
    """Carga el joblib una sola vez y reutiliza el mismo objeto en las siguientes llamadas."""
    if not ruta.exists():
        raise FileNotFoundError("Modelo no econtrado. Ejecuta uv run entrenar")
    
    model = joblib.load(ruta)
    return model