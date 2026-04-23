# Demo DevSecOps con FastAPI, PostgreSQL y OWASP ZAP

Aplicacion minima para una simulacion academica local. La demo muestra una app web sencilla que puede levantarse con Docker y analizarse con OWASP ZAP dentro de un flujo DevSecOps.

No es una plantilla de produccion. Incluye controles de seguridad deliberadamente incompletos para que ZAP pueda reportar hallazgos utiles durante la practica.

## Herramientas minimas

Para ejecutar y probar la simulacion necesitas:

- Docker Desktop o Docker Engine con Docker Compose.
- Un navegador web.
- Git, solo si vas a clonar el repositorio desde cero.

Opcional:

- OWASP ZAP Desktop, si quieres ejecutar el escaneo manualmente desde la interfaz grafica.
- Un editor como VS Code, si quieres revisar o modificar el codigo.

## Estructura del proyecto

```text
demo-zap/
|-- backend/
|   |-- app/
|   |   |-- auth.py
|   |   |-- database.py
|   |   |-- main.py
|   |   |-- models.py
|   |   `-- schemas.py
|   |-- Dockerfile
|   `-- requirements.txt
|-- db/
|   `-- init.sql
|-- frontend/
|   |-- src/
|   |   |-- app.js
|   |   |-- index.html
|   |   `-- styles.css
|   |-- Dockerfile
|   `-- nginx.conf
|-- zap-reports/
|-- docker-compose.yml
`-- README.md
```

## Servicios

- `frontend`: interfaz HTML, CSS y JavaScript servida con Nginx.
- `backend`: API en Python con FastAPI.
- `db`: base de datos PostgreSQL con datos demo.
- `zap`: servicio opcional para ejecutar un escaneo baseline de OWASP ZAP.

## Levantar la aplicacion

Desde la raiz del proyecto, ejecuta:

```bash
docker compose up --build
```

Cuando los contenedores esten arriba, abre:

- Frontend: <http://localhost:3000>
- Documentacion de la API: <http://localhost:8000/docs>
- Healthcheck: <http://localhost:8000/health>

Usuario demo:

- Usuario: `demo`
- Contrasena: `demo123`

## Probar funcionamiento basico

1. Entra a <http://localhost:3000>.
2. Inicia sesion con el usuario demo.
3. Revisa el perfil y la lista de comentarios.
4. Publica un comentario para confirmar que el frontend, backend y la base de datos estan comunicandose correctamente.

Endpoints principales:

- `POST /api/login`
- `GET /api/profile`
- `GET /api/comments`
- `POST /api/comments`

## Ejecutar OWASP ZAP con Docker

Con la aplicacion levantada, ejecuta en otra terminal:

```bash
docker compose --profile zap run --rm zap
```

Los reportes se generan en:

```text
zap-reports/zap-report.html
zap-reports/zap-report.json
```

Para revisar el reporte HTML, abre `zap-reports/zap-report.html` en el navegador.

## Ejecutar ZAP manualmente

Si usas OWASP ZAP Desktop:

1. Levanta la app con `docker compose up --build`.
2. Abre ZAP Desktop.
3. Ejecuta un escaneo contra:

```text
http://localhost:3000
```

## Reiniciar la simulacion

Para detener los servicios:

```bash
docker compose down
```

Para reiniciar tambien la base de datos y volver a cargar los datos demo:

```bash
docker compose down -v
docker compose up --build
```

## Hallazgos esperados en ZAP

Segun la version de ZAP y la configuracion del escaneo, pueden aparecer alertas como:

- Cabeceras de seguridad ausentes o incompletas, por ejemplo `Content-Security-Policy`, `X-Frame-Options` o `X-Content-Type-Options`.
- CORS permisivo en la API.
- Cookie de sesion sin endurecimiento completo para produccion.
- Mensajes de error descriptivos.
- Falta de controles adicionales sobre entrada de usuario.
- Ausencia de HTTPS en entorno local.

## Controles flojos incluidos a proposito

- CORS permite cualquier origen.
- El token se guarda en `localStorage`.
- La cookie `lab_session` no usa `Secure` y es accesible desde JavaScript.
- No se agregan cabeceras HTTP de endurecimiento en Nginx ni FastAPI.
- El hashing de contrasena usa SHA-256 simple para mantener la demo corta.
- La validacion de comentarios solo evita textos vacios.

## Recomendaciones para una segunda iteracion DevSecOps

- Agregar cabeceras `Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy` y `Permissions-Policy`.
- Restringir CORS al origen real del frontend.
- Usar cookies `HttpOnly`, `Secure` y `SameSite=Strict` cuando aplique.
- Reemplazar SHA-256 simple por `bcrypt` o `argon2`.
- Reducir detalle en errores de autenticacion.
- Agregar validacion de longitud y formato para entradas.
- Configurar HTTPS en ambientes fuera del laboratorio local.
- Ejecutar ZAP en CI con umbrales de severidad para fallar builds inseguros.
