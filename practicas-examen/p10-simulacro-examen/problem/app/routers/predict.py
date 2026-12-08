"""POST /predict: riesgo de retraso de un envio (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from envios.inference import predecir
from envios.schemas import EnvioEntrada, PrediccionSalida

router = APIRouter(
    dependencies=[Depends(verificar_api_key)],
    tags=["prediccion"])

@router.post(
    "/predict",
    response_model=PrediccionSalida,
    responses={
        401: {"description": "API key ausente o inválida"},
        503: {"description": "Modelo no disponible"},
    },
)
def predict(body: EnvioEntrada, modelo: ModeloDep) -> PrediccionSalida:
    """Predice la probabilidad de retraso y el nivel de riesgo de un envio."""
    return predecir(body, modelo)