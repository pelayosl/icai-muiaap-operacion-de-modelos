"""Variables del modelo y preparacion de la entrada (TU)."""
import pandas as pd

NUMERICAS = [
    "antelacion_dias",
    "noches",
    "adultos",
    "ninos",
    "precio_noche",
    "cancelaciones_previas",
    "peticiones_especiales",
]
CATEGORICAS = ["canal"]
# Orden exacto de columnas con el que se entreno el modelo (HECHO, lo usa train.py)
VARIABLES = NUMERICAS + CATEGORICAS


def validar_campos(datos: dict) -> None:
    """Lanza ValueError si faltan variables o sobran campos."""
    for var in VARIABLES:
        if var not in datos:
            raise ValueError(f"Falta la variable: {var}")
    for key in datos.keys():
        if key not in VARIABLES:
            raise ValueError(f"Variable no esperada: {key}")
    

def preparar_fila(datos: dict) -> pd.DataFrame:
    """Devuelve un DataFrame de una fila con las columnas en el orden de VARIABLES."""
    validar_campos(datos)
    return pd.DataFrame(
        [[datos[v] for v in VARIABLES]],
        columns=VARIABLES
    )