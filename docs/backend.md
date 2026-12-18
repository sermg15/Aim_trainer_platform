# Backend — Aim Trainer Platform

## 1. Objetivo

El backend tiene como objetivo centralizar la comunicación entre las aplicaciones de la plataforma y la base de datos.

En su primera versión permite crear y consultar jugadores persistentes. Actualmente es utilizado por Unity para la creación y consulta de jugadores. Posteriormente será utilizado también por la aplicación web, evitando que los clientes tengan que conectarse directamente a la base de datos.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje de desarrollo del backend. |
| FastAPI | Creación de la API REST y definición de endpoints. |
| Uvicorn | Servidor de ejecución de la aplicación. |
| Psycopg 3 | Conexión con PostgreSQL y ejecución de consultas SQL. |
| Pydantic | Definición y validación de los datos de la API. |
| python-dotenv | Carga de variables de entorno. |
| Swagger UI | Documentación interactiva y pruebas manuales de los endpoints. |

## 3. Estructura del backend

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Definición de endpoints y gestión de respuestas HTTP. |
| `database.py` | Configuración y conexión con PostgreSQL. |
| `players.py` | Operaciones de creación y consulta de jugadores. |
| `schemas.py` | Definición y validación de los modelos de datos. |
| `requirements.txt` | Dependencias necesarias para ejecutar el backend. |

## 4. Endpoints disponibles

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Comprueba que la API está funcionando. |
| GET | `/health/database` | Comprueba la conexión con PostgreSQL. |
| GET | `/players` | Obtiene los jugadores registrados. |
| POST | `/players` | Crea un nuevo jugador. |

Para crear un jugador se envía un JSON que contiene el campo `username`. PostgreSQL genera automáticamente el identificador UUID y la fecha de creación.

### Códigos de respuesta

| Código HTTP | Descripción |
|---|---|
| 200 | Petición realizada correctamente. |
| 201 | Jugador creado correctamente. |
| 409 | Nombre de usuario duplicado. |
| 422 | Datos de entrada inválidos. |
| 503 | Base de datos no disponible. |

## 5. Puesta en marcha

Es necesario tener PostgreSQL en funcionamiento y configurar previamente el archivo `.env` de `Database/infrastructure`.

Desde la carpeta `backend`:

1. Crear un entorno virtual mediante `python -m venv .venv`.
2. Activar el entorno virtual mediante `.\.venv\Scripts\Activate.ps1` en PowerShell.
3. Instalar las dependencias mediante `python -m pip install -r requirements.txt`.
4. Ejecutar el backend mediante `python -m uvicorn main:app --reload`.

La API estará disponible en `http://127.0.0.1:8000`.

La documentación interactiva y las pruebas manuales de los endpoints estarán disponibles en `http://127.0.0.1:8000/docs`.

## 6. Validación

Se han realizado pruebas manuales mediante Swagger UI para comprobar:

- Funcionamiento de la API.
- Conexión con PostgreSQL.
- Creación y consulta de jugadores.
- Rechazo de datos inválidos y usuarios duplicados.
- Gestión de errores de conexión.

## 7. Limitaciones actuales

En esta versión, el backend se ejecuta localmente fuera de Docker.

La creación y selección de jugadores no constituye un sistema de autenticación. La gestión de contraseñas y la persistencia de partidas se abordarán en desarrollos posteriores.