# Aim Trainer Platform

## ¿Qué es Aim Trainer Platform?

Proyecto desarrollado como Trabajo de Fin de Grado de Ingeniería de Computadores.

El objetivo del proyecto es desarrollar de forma iterativa e incremental una plataforma de Aim Trainer formada por un videojuego desarrollado en Unity y un conjunto de herramientas para registrar, almacenar, analizar y visualizar los datos generados durante las partidas.

El proyecto incorpora prácticas y herramientas DevOps para organizar y automatizar progresivamente los procesos de desarrollo, integración, pruebas y documentación.

## Estado actual

El proyecto se encuentra actualmente en desarrollo y está compuesto por los siguientes componentes:

### Unity

- Ejecución de partidas configurables.
- Interfaz de usuario y HUD.
- Creación y selección de jugadores mediante el backend.
- Gestión de errores de comunicación y validación de formularios.
- Registro de sesiones, objetivos, aciertos, timeouts, clics y tiempos de reacción.
- Asociación de partidas al identificador UUID del jugador seleccionado.
- Exportación de los datos de las partidas en formato JSON.

### Backend

- API REST desarrollada con Python y FastAPI.
- Conexión con PostgreSQL mediante Psycopg 3.
- Creación y consulta de jugadores persistentes.
- Validación de datos y gestión de errores.
- Documentación interactiva mediante Swagger UI.

### Base de datos

- PostgreSQL como sistema de almacenamiento persistente.
- Infraestructura desplegada mediante Docker Compose.
- Adminer como herramienta de administración.
- Almacenamiento de jugadores mediante identificadores únicos UUID.

### DevOps

- Jenkins configurado como Multibranch Pipeline.
- Integración con GitHub mediante webhooks.
- Validación automática del contrato JSON y de la coherencia de los datos.
- Generación automática de documentación Markdown a partir del contexto de los cambios del repositorio.

### Aplicación web

- Prototipo de visualización de datos y estadísticas de las partidas.
- Pendiente de integración con el backend.

Unity se encuentra integrado con el backend para la creación y selección de jugadores persistentes. Actualmente no se dispone de autenticación mediante contraseña ni de almacenamiento de partidas en la base de datos. Las sesiones continúan exportándose localmente en formato JSON.

## Arquitectura

La arquitectura de la plataforma se organiza en componentes independientes.

El backend centraliza la comunicación entre Unity y PostgreSQL, evitando el acceso directo del videojuego a la base de datos.

Actualmente, la plataforma permite crear y seleccionar jugadores persistentes desde Unity mediante peticiones HTTP.

```text
Unity ←→ Backend ←→ PostgreSQL
```

Cada partida se asocia al identificador UUID del jugador seleccionado y genera un archivo JSON con los datos de la sesión.

```text
Unity → JSON de sesión → Validación Python / Jenkins
```

La arquitectura se ampliará progresivamente para incorporar el análisis de partidas, su almacenamiento persistente y la integración con la aplicación web.

## Tecnologías

| Tecnología | Función |
|---|---|
| Unity 2020.3.33f1 | Desarrollo del Aim Trainer. |
| C# | Lógica del videojuego. |
| Python | Backend, validación y análisis de datos. |
| FastAPI | Desarrollo de la API REST. |
| Uvicorn | Ejecución del backend. |
| PostgreSQL | Almacenamiento persistente de datos. |
| Psycopg 3 | Comunicación entre Python y PostgreSQL. |
| Pydantic | Validación de datos de la API. |
| Adminer | Administración de la base de datos. |
| JSON Schema | Definición y validación del contrato de datos. |
| HTML, CSS y JavaScript | Desarrollo de la aplicación web. |
| Jenkins | Integración continua y automatización. |
| Docker y Docker Compose | Contenerización y gestión de servicios. |
| Git y GitHub | Control de versiones y gestión del desarrollo. |

## Estructura del repositorio

```text
Aim_trainer_platform/
├── backend/
├── Database/
│   ├── infrastructure/
│   └── sql/
├── DevOps/
│   ├── documentation/
│   └── json-validation/
├── docs/
│   ├── images/
│   ├── backend.md
│   ├── database.md
│   ├── devops_jenkins.md
│   ├── unity.md
│   └── web_app.md
├── unity_game/
│   └── AimTrainer/
├── web_app/
├── Dockerfile
├── Jenkinsfile
├── .gitignore
└── README.md
```

| Directorio | Contenido |
|---|---|
| `backend/` | API REST, conexión con la base de datos y lógica del backend. |
| `Database/` | Infraestructura y scripts SQL de la base de datos. |
| `DevOps/` | Herramientas de validación, integración continua y automatización documental. |
| `docs/` | Documentación técnica de los componentes. |
| `unity_game/` | Proyecto Unity del Aim Trainer. |
| `web_app/` | Aplicación web de visualización de datos. |

Los archivos generados localmente, entornos virtuales y archivos que contienen credenciales quedan excluidos del control de versiones mediante `.gitignore`.

## Ejecutar el proyecto

### Requisitos

- Unity 2020.3.33f1.
- Python 3.
- Docker y Docker Compose.
- Git.

### Obtener el repositorio

```bash
git clone https://github.com/sermg15/Aim_trainer_platform.git
```
### Base de datos

Desde el directorio `Database/infrastructure/`, crear el archivo `.env` utilizando `.env.example` como plantilla y configurar las credenciales locales.

Levantar los servicios:

```bash
docker compose up -d
```

Adminer estará disponible en:

```text
http://127.0.0.1:8081
```

Para inicializar el modelo de datos, seguir las instrucciones de la [documentación de la base de datos](docs/database.md).

### Backend

Con PostgreSQL en funcionamiento y la tabla de jugadores inicializada, crear y activar un entorno virtual Python desde el directorio `backend/`.

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Ejecutar el backend:

```bash
python -m uvicorn main:app --reload
```

La API estará disponible en:

```text
http://127.0.0.1:8000
```

La documentación interactiva Swagger UI estará disponible en:

```text
http://127.0.0.1:8000/docs
```

Más información en [Documentación del backend](docs/backend.md).

### Unity

Para utilizar las funcionalidades de creación y selección de jugadores es necesario tener PostgreSQL y el backend en funcionamiento.

Abrir mediante Unity Hub el proyecto situado en:

```text
unity_game/AimTrainer
```

Utilizar la versión de Unity indicada en los requisitos.

Comprobar que la dirección del backend configurada en PlayerApiClient corresponde al entorno de ejecución. Por defecto:

```text
http://127.0.0.1:8000
```

Abrir la escena inicial y ejecutar el juego.

Desde el menú principal se puede crear un nuevo jugador o seleccionar uno existente antes de acceder a la configuración de partida.

Al finalizar una partida, se genera un archivo JSON asociado al identificador persistente del jugador seleccionado.

Más información en [Documentación de Unity](docs/unity.md).

### DevOps

La configuración de Jenkins y las herramientas de automatización se describen en la [documentación de DevOps y Jenkins](docs/devops_jenkins.md).

## Estrategia de ramas

El proyecto utiliza un flujo de trabajo basado en ramas:

- `main`: versiones estables y validadas de la plataforma.
- `develop`: rama principal de integración durante el desarrollo.
- `feature/...`: desarrollo de nuevas funcionalidades.
- `fix/...`: corrección de errores.
- `docs/...`: cambios exclusivamente documentales.
- `hotfix/...`: correcciones críticas sobre versiones estables.

Cada rama de trabajo puede abarcar una o varias tareas relacionadas con una misma funcionalidad.

Una vez completado y probado el desarrollo, se realiza un Pull Request hacia `develop`.

## Convención de commits

Se utilizan prefijos que permiten identificar el propósito de cada cambio:

```text
feat: nueva funcionalidad
fix: corrección de errores
docs: documentación
test: pruebas
refactor: cambios internos
ci: integración continua
chore: mantenimiento
```

## Versionado

El proyecto distingue entre dos niveles de versionado:

- **Versiones de componente:** identifican incrementos independientes de Unity, backend, frontend, esquema de datos y pipeline.
- **Versiones globales:** representan estados integrados y validados de toda la plataforma.

Los tags de componente se crean sobre estados integrados y validados en `develop`, mientras que los tags globales se crean sobre versiones estables de `main`.

Durante el desarrollo se utilizan versiones globales `v0.x.0`. La versión `v1.0.0` representará la primera versión completa del sistema dentro del alcance del TFG.

## Metodología de desarrollo

El proyecto sigue una metodología **iterativa e incremental**.

Cada iteración incorpora nuevas funcionalidades o mejoras sobre el estado anterior del sistema, junto con prácticas DevOps y comprobaciones que permiten validar los incrementos desarrollados.

La planificación, el seguimiento de tareas, las decisiones técnicas y el histórico de avances por iteraciones se mantienen en Notion.

## Documentación técnica

- [Unity](docs/unity.md)
- [Backend](docs/backend.md)
- [Base de datos](docs/database.md)
- [DevOps y Jenkins](docs/devops_jenkins.md)
- [Aplicación web](docs/web_app.md)

## Autor

Proyecto desarrollado por Sergio Martínez González como Trabajo de Fin de Grado de Ingeniería de Computadores.