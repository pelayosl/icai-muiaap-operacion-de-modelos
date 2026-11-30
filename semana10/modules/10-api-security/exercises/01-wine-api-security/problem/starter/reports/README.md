# S10.7 — Informe de carga

## Cómo se ha medido

| Dato | Valor |
| --- | --- |
| Comando de la API | `uv run fastapi dev` (1 proceso) |
| Comando de Locust | `uv run --group load locust -f locustfile.py --headless -u 20 -r 5 -t 1m --host http://127.0.0.1:8000 --csv reports/s10` |
| Cliente usado | `front` |
| `rate_limit_per_minute` del cliente | 60 |
| Máquina | Intel Core Ultra 7 155U, Windows 11 |

Archivos generados por Locust y versionados junto a este informe:
`s10_stats.csv`, `s10_failures.csv` y `s10_stats_history.csv`.

## Resultados

| Endpoint | Peticiones | RPS | p50 (ms) | p95 (ms) | Fallos | % 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /v1/predictions` | 679 | 12,21 | 9 | 38 | 621 | 91,5 % |
| `/v1/predictions [422]` | 81 | 1,46 | 9 | 37 | 79 | n/a |
| `GET /health` | 104 | 1,87 | 7 | 19 | 0 | n/a |
| Aggregated | 864 | 15,54 | 9 | 37 | 700 | 81,0 % |

`% 429` = fallos `429` de `s10_failures.csv` / peticiones de
`POST /v1/predictions` × 100.

## Análisis

- El límite deja pasar 60 peticiones por minuto y Locust pidió 760 al endpoint
  protegido (679 + 81). Pasaron 58 + 2 = 60 y se rechazaron 700, un 92,1 %, que
  cuadra con 1 - 60/760. Los 79 fallos de la fila `[422]` también son `429`.
- `GET /health` tiene p50 de 7 ms y p95 de 19 ms; `POST /v1/predictions`, 9 ms
  y 38 ms. La diferencia es el coste de autenticar, contar la cuota y validar.
- Con dos workers cada proceso tendría su propio contador en memoria y `front`
  podría llegar a 120 peticiones por minuto.
- Para medir capacidad usaría un cliente con un límite muy por encima de la
  carga e iría subiendo usuarios hasta ver crecer el p95.
