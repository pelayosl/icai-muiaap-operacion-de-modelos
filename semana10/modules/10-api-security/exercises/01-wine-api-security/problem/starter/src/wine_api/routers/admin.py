from fastapi import APIRouter, Depends

from wine_api.dependencies import RequestIdDep, SettingsDep
from wine_api.rate_limit import RateLimiterDep
from wine_api.schemas import ClientUsage, ErrorResponse, UsageResponse
from wine_api.security import require_scope

router = APIRouter(
    prefix="/v1/admin",
    tags=["admin"],
    dependencies=[Depends(require_scope("admin"))],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Falta la API key o no es válida.",
        },
        403: {"model": ErrorResponse, "description": "La API key no tiene el scope."},
    },
)


@router.get(
    "/usage",
    summary="Consultar el consumo de cada cliente",
    response_description="Peticiones en la ventana actual y límite por cliente.",
)
def read_usage(
    settings: SettingsDep, limiter: RateLimiterDep, request_id: RequestIdDep
) -> UsageResponse:
    """Devuelve, por cliente configurado y ordenado por nombre, las peticiones
    contadas en la ventana actual y su límite por minuto. Exige el scope `admin`
    y nunca incluye las claves.
    """

    clients = [
        ClientUsage(
            client=name,
            requests_in_window=limiter.usage(name),
            limit=client.rate_limit_per_minute,
        )
        for name, client in sorted(settings.clients.items())
    ]
    return UsageResponse(clients=clients, request_id=request_id)
