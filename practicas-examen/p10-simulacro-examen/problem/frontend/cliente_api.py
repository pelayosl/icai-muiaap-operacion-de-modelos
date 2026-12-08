"""Cliente HTTP que conecta el frontend con la API (C4).

Configuracion (entorno o .env): API_URL y API_KEY.
"""
import os
from dataclasses import dataclass, field

import httpx
from dotenv import load_dotenv
from pydantic import ValidationError

from envios.schemas import PrediccionSalida

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "")
TIMEOUT_SEGUNDOS = 10.0

# (HECHO)
ETIQUETAS = {
    "distancia_km": "Distancia (km)",
    "peso_kg": "Peso (kg)",
    "dias_prometidos": "Días prometidos",
    "transportista": "Transportista",
    "es_internacional": "Envío internacional",
    "envios_en_cola": "Envíos en cola",
}
MENSAJE_API_NO_DISPONIBLE = "No se puede conectar con el servicio de predicción."
MENSAJE_NO_AUTORIZADO = "El frontend no está autorizado a usar la API (revisar API_KEY)."
MENSAJE_MODELO_NO_DISPONIBLE = "El modelo no está disponible en este momento."
MENSAJE_ERROR_INESPERADO = "Ha ocurrido un error inesperado."


@dataclass
class Respuesta:
    """Lo que recibe app.py (HECHO)."""

    ok: bool
    prediccion: PrediccionSalida | None = None
    errores: list[str] = field(default_factory=list)


def traducir_errores(detalle: list[dict]) -> list[str]:
    """`detail` de un 422 de FastAPI -> frases con la etiqueta del formulario (HECHO)."""
    mensajes = []
    for error in detalle:
        loc = error.get("loc", [])
        etiqueta = ETIQUETAS.get(loc[1] if len(loc) > 1 else None, "Envío")
        mensajes.append(f"{etiqueta}: {error.get('msg', '').removeprefix('Value error, ')}")
    return mensajes


def crear_cliente() -> httpx.Client:
    """Cliente con URL base, cabecera X-API-Key y timeout."""
    return httpx.Client(
        base_url=API_URL,
        headers={"X-API-Key": API_KEY},
        timeout=httpx.Timeout(TIMEOUT_SEGUNDOS),
    )


def consultar(valores: dict, cliente: httpx.Client | None = None) -> Respuesta:
    """POST /predict y traduccion del resultado a una Respuesta."""
    if cliente is None:
        with crear_cliente() as cliente:
            return consultar(valores, cliente)
    try:
        response = cliente.post("/predict", json=valores)
        if response.status_code == 200:
            try:
                prediccion = PrediccionSalida.model_validate(response.json())
            except (ValueError, ValidationError):
                # 200 con un cuerpo que no cumple el contrato de salida
                return Respuesta(ok=False, errores=[MENSAJE_ERROR_INESPERADO])
            return Respuesta(ok=True, prediccion=prediccion)
        elif response.status_code == 422:
            return Respuesta(ok=False, errores=traducir_errores(response.json()["detail"]))
        elif response.status_code == 401:
            return Respuesta(ok=False, errores=[MENSAJE_NO_AUTORIZADO])
        elif response.status_code == 503:
            return Respuesta(ok=False, errores=[MENSAJE_MODELO_NO_DISPONIBLE])
        else:
            return Respuesta(ok=False, errores=[MENSAJE_ERROR_INESPERADO])
    except httpx.HTTPError:
        return Respuesta(ok=False, errores=[MENSAJE_API_NO_DISPONIBLE])
