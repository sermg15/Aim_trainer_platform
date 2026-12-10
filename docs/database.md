# Database — Aim Trainer Platform

## 1. Objetivo

La base de datos permite almacenar de forma persistente los datos de la plataforma, compartiendo la información entre Unity y la futura aplicación web mediante un backend común.

En esta primera versión se almacena únicamente la información básica de los jugadores.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| PostgreSQL | Sistema de gestión de bases de datos relacionales. |
| Docker | Ejecución de los servicios mediante contenedores. |
| Docker Compose | Definición y gestión conjunta de los servicios. |
| Adminer | Interfaz gráfica para gestionar y consultar la base de datos. |

Se utiliza PostgreSQL por su capacidad para gestionar datos relacionados, garantizar su integridad y facilitar la futura ampliación del almacenamiento de partidas y estadísticas.

## 3. Estructura de archivos

| Archivo | Responsabilidad |
|---|---|
| `Database/infrastructure/docker-compose.yml` | Configuración de PostgreSQL y Adminer. |
| `Database/infrastructure/.env` | Variables de entorno y credenciales locales. |
| `Database/infrastructure/.env.example` | Plantilla de las variables de entorno necesarias. |
| `Database/sql/001_create_users.sql` | Script de creación de la tabla de jugadores. |

El archivo `.env` queda excluido del control de versiones mediante `.gitignore` para evitar publicar las credenciales de acceso.

## 4. Infraestructura

Docker Compose define dos servicios:

- PostgreSQL: servicio encargado de almacenar los datos.
- Adminer: herramienta auxiliar para gestionar la base de datos desde el navegador.

Ambos servicios se comunican mediante la red interna creada por Docker Compose.

PostgreSQL utiliza un volumen persistente denominado `postgres_data`, que permite conservar la información aunque se eliminen y vuelvan a crear los contenedores.

También se configura un healthcheck mediante `pg_isready` para comprobar la disponibilidad de PostgreSQL.

## 5. Modelo de datos

Base de datos: `aimtrainer`.

Esquema: `public`.

Tabla: `users`.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Clave primaria generada automáticamente. |
| `username` | VARCHAR(50) | Nombre de usuario único y obligatorio. |
| `created_at` | TIMESTAMPTZ | Fecha de creación generada automáticamente. |

### Restricciones

- Todos los campos son obligatorios.
- El nombre debe tener entre 3 y 50 caracteres.
- No se permiten espacios normales al principio ni al final del nombre.
- No se permiten nombres duplicados, independientemente de las mayúsculas y minúsculas.

## 6. Puesta en marcha

Desde la carpeta `Database/infrastructure`:

1. Crear el archivo `.env` utilizando `.env.example` como plantilla.
2. Validar la configuración mediante `docker compose config --quiet`.
3. Levantar los servicios mediante `docker compose up -d`.
4. Comprobar su estado mediante `docker compose ps`.

Adminer estará disponible en `http://127.0.0.1:8081`.

Para inicializar la tabla de jugadores se debe ejecutar el contenido de `001_create_users.sql` desde Adminer.

Los servicios pueden detenerse y eliminarse mediante `docker compose down`, conservando los datos almacenados en el volumen persistente.

No debe utilizarse la opción `-v` si se desea conservar la información.

## 7. Validación

Se han realizado las siguientes pruebas:

- Arranque de PostgreSQL y Adminer.
- Conexión a la base de datos desde Adminer.
- Creación y comprobación de la estructura de la tabla `users`.
- Operaciones SQL de inserción, consulta, modificación y eliminación.
- Validación de restricciones.
- Persistencia de los datos tras recrear los contenedores.

## 8. Ampliaciones futuras

La base de datos se ampliará posteriormente para incorporar la autenticación de jugadores, el almacenamiento de partidas y los datos necesarios para el análisis de resultados.