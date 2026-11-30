# Nota de versionado

La API pasa a 2.0.0 porque ahora exige `X-API-Key`: un cliente de la 1.x que
llamaba sin clave recibe 401. Es un cambio incompatible y por eso sube la
versión mayor. El front de S7 tiene que enviar su clave de `front` en la
cabecera `X-API-Key` de cada predicción. También tiene que reaccionar a
`unauthorized`, `forbidden` y `rate_limited`; en este último caso, esperando los
segundos de `Retry-After`. La clave la guardaría en la configuración del front,
en una variable de entorno o en `.streamlit/secrets.toml`, siempre fuera de Git
y nunca en el código.
