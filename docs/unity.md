# Componente Unity

## 1. Información general

Unity 2020.3.33f1
unity_game/AimTrainer

## 2. Objetivo del componente

El componente Unity implementa el videojuego Aim Trainer.

Sus responsabilidades principales son:

- gestionar la creación y selección de jugadores mediante el backend;
- ejecutar las sesiones de entrenamiento;
- gestionar objetivos e interacción del jugador;
- aplicar la configuración seleccionada;
- mostrar información de la partida mediante HUD y menús;
- registrar la telemetría generada;
- asociar cada sesión al identificador persistente del jugador;
- exportar los datos de sesión para su posterior análisis.

## 3. Arquitectura actual

La lógica del juego se divide en distintos scripts con responsabilidades separadas.

### GameManager

Coordina el ciclo general de la partida y mantiene su estado.

Sus principales responsabilidades son:

- iniciar una partida aplicando la configuración seleccionada;
- controlar los estados de juego, pausa y reanudación;
- cancelar o finalizar una partida;
- inicializar y actualizar GameData;
- coordinar el registro de la sesión;
- recibir los eventos generados por otros sistemas;
- notificar la finalización de la partida mediante OnGameEnded;
- comprobar que existe un jugador seleccionado con un identificador válido antes de iniciar una partida;
- recuperar el identificador persistente del jugador desde PlayerManager;
- proporcionar dicho identificador a SessionRecorder al iniciar la sesión.

### TargetManager

Gestiona los objetivos de la partida.

Sus responsabilidades principales son:

- crear objetivos;
- calcular sus posiciones de aparición;
- controlar el número total de objetivos;
- asignar identificadores;
- aplicar el tamaño configurado;
- eliminar objetivos tras un acierto o timeout;
- notificar mediante eventos la aparición, acierto o expiración de objetivos.

Los principales eventos generados son:

```
OnTargetSpawned
OnTargetHit
OnTargetTimeout
OnGameFinished
```

### Target

Representa un objetivo individual.

Cada objetivo mantiene su identificador y controla su propio tiempo de vida. Puede finalizar mediante:

- acierto del jugador;
- expiración al superar el tiempo máximo permitido.

El tiempo de vida se actualiza mediante Time.deltaTime, por lo que queda detenido automáticamente cuando la partida está pausada.

### InputManager

Gestiona la interacción del jugador mediante raycasting.

Diferencia entre:

- clic sobre un objetivo;
- clic fallido.

Antes de procesar un clic comprueba que:

- exista una partida activa;
- la partida no esté pausada;
- el cursor no se encuentre sobre un elemento de interfaz;
- el clic esté dentro del área jugable definida.

Los clics válidos se comunican a SessionRecorder. Los clics fallidos también generan un evento utilizado para actualizar los datos mostrados en la interfaz.

### SessionRecorder

Gestiona la telemetría generada durante una sesión.

Sus principales responsabilidades son:

- iniciar una nueva sesión;
- registrar objetivos;
- registrar clics;
- registrar aciertos y timeouts;
- calcular tiempos relativos y tiempos de reacción;
- mantener los datos de la sesión;
- serializar la información;
- exportar el resultado a un archivo JSON;
- descartar los datos cuando una partida es cancelada.

La serialización se realiza mediante Newtonsoft.Json.

### GameData

Mantiene los datos simplificados necesarios para representar el estado de la partida en la interfaz.

Actualmente contiene información como:

- objetivo actual;
- número total de objetivos;
- aciertos;
- clics fallidos;
- timeouts;
- tiempo transcurrido;
- métricas necesarias para el resumen final.

No sustituye a SessionData, ya que su objetivo es representar el estado necesario para la interfaz y no almacenar toda la telemetría de la sesión.

### HUDController

Actualiza la información mostrada durante la partida utilizando los valores almacenados en GameData.

El controlador únicamente representa información y no modifica la lógica del juego.

### GameSummaryUI

Actualiza el resumen mostrado al finalizar una partida.

Utiliza los datos finales almacenados en GameData, incluyendo:

- número de objetivos;
- aciertos;
- clics fallidos;
- timeouts;
- precisión;
- tiempo medio de reacción;
- mejor tiempo de reacción.

### MenuManager

Gestiona la navegación y visibilidad de las diferentes pantallas.

Entre ellas se encuentran:

- menú principal;
- selección y creación de jugador;
- configuración;
- HUD de partida;
- pausa;
- confirmación de salida;
- resumen final.

Además de gestionar la navegación, MenuManager se encarga de:

- recoger los datos introducidos en los formularios de registro y selección de jugadores;
- solicitar las operaciones correspondientes a PlayerManager;
- mostrar mensajes de información y error;
- desactivar temporalmente los elementos de interacción mientras existe una petición pendiente;
- permitir el acceso a la configuración únicamente tras seleccionar correctamente un jugador;
- comprobar la disponibilidad de un perfil válido antes de iniciar una partida.

La navegación hacia el siguiente menú depende del resultado de la operación solicitada.

MenuManager no realiza peticiones HTTP directamente ni controla el estado interno de la partida.

### GameSettings

Representa los parámetros seleccionados antes de comenzar una partida.

Actualmente contiene:

- número máximo de objetivos;
- multiplicador de tamaño de los objetivos.

### PlayerApiClient

Gestiona la comunicación HTTP entre Unity y el backend mediante UnityWebRequest.

Sus principales responsabilidades son:

- configurar la dirección del backend y el tiempo máximo de espera;
- consultar los jugadores existentes mediante GET /players;
- crear jugadores mediante POST /players;
- serializar y deserializar los datos JSON utilizando Newtonsoft.Json;
- gestionar las respuestas HTTP y los errores de comunicación;
- comunicar los resultados mediante callbacks.

Las peticiones se realizan mediante corrutinas para evitar bloquear la ejecución del juego mientras se espera la respuesta del servidor.

### PlayerCreateRequest

Representa los datos enviados al backend para crear un jugador.

Contiene únicamente el nombre de usuario (`username`).

### PlayerResponse

Representa los datos de un jugador recuperado desde el backend.

| Campo JSON | Propiedad C# | Descripción |
|---|---|---|
| `id` | Id | Identificador UUID del jugador. |
| `username` | Username | Nombre del jugador. |
| `created_at` | CreatedAt | Fecha de creación del perfil. |

Los identificadores y las fechas de creación son generados por PostgreSQL, no por Unity.

### PlayerManager

Gestiona la creación y selección de jugadores durante la ejecución de la aplicación.

Sus principales responsabilidades son:

- realizar una validación básica de los nombres introducidos;
- solicitar la creación y consulta de jugadores mediante PlayerApiClient;
- comprobar la existencia del jugador seleccionado;
- comprobar la validez de su identificador UUID;
- almacenar el perfil seleccionado en CurrentPlayer;
- evitar peticiones simultáneas mediante IsBusy;
- interpretar los errores de la API y proporcionar mensajes comprensibles;
- eliminar el perfil seleccionado cuando corresponde.

El perfil se mantiene en memoria durante la ejecución del juego. La persistencia del jugador se realiza en PostgreSQL a través del backend.

## 4. Flujo de ejecución
## 4. Flujo de ejecución

### Creación de jugador

```text
Register Menu
    ↓
MenuManager.CreateNewPlayer()
    ↓
PlayerManager.RegisterPlayer()
    ↓
PlayerApiClient.CreatePlayer()
    ↓
POST /players → Backend → PostgreSQL
    ↓
Respuesta de la API
    ├── Éxito → Login Menu
    └── Error → Mensaje en Register Menu
```

Cuando se crea correctamente un jugador, se rellena automáticamente su nombre en el formulario de selección.

### Selección de jugador

```text
Login Menu
    ↓
MenuManager.LoginPlayer()
    ↓
PlayerManager.SelectPlayer()
    ↓
PlayerApiClient.GetPlayers()
    ↓
GET /players → Backend → PostgreSQL
    ↓
Comprobación del jugador
    ├── Existe → CurrentPlayer → Settings Menu
    └── Error o no existe → Mensaje en Login Menu
```

El perfil seleccionado se mantiene en memoria para su utilización durante las partidas.

Este proceso permite seleccionar perfiles existentes, pero no constituye un sistema de autenticación.

### Inicio de partida

```text
Settings Menu
    ↓
MenuManager.StartGame()
    ↓
Comprobación de jugador válido
    ↓
GameManager.StartGame()
    ↓
Obtención del UUID desde PlayerManager
    ↓
Inicialización de GameData
    ↓
SessionRecorder.StartSession(playerId, ...)
    ↓
TargetManager.StartGame()
    ↓
Spawn de objetivos
```

Si no existe un jugador válido, se impide el inicio de la partida.

El identificador del jugador se obtiene del perfil seleccionado, sin necesidad de realizar una nueva petición HTTP al comenzar cada sesión.

Durante la partida, los diferentes sistemas generan eventos que permiten mantener actualizado el estado:

```
TargetManager
    ├── Target spawn
    ├── Hit
    └── Timeout
           ↓
       GameManager
           ↓
       GameData
           ↓
     HUDController
```

Los clics del jugador son procesados por InputManager y enviados a SessionRecorder para su registro.

La partida puede seguir tres caminos principales.

### Finalización normal

```
Último objetivo
    ↓
TargetManager.OnGameFinished
    ↓
GameManager.EndGame()
    ↓
Cálculo de datos finales
    ↓
SessionRecorder.EndSession()
    ↓
Exportación JSON
    ↓
GameManager.OnGameEnded
    ↓
MenuManager
    ↓
Resumen final
```

### Pausa y reanudación

```
Pause
    ↓
GameManager.PauseGame()
    ↓
Time.timeScale = 0

Continue
    ↓
GameManager.ContinueGame()
    ↓
Time.timeScale = 1
```

Mientras la partida está pausada no avanzan los tiempos de vida de los objetivos ni los tiempos relativos registrados en la sesión.

### Cancelación

```
Pause
    ↓
Exit Game
    ↓
Confirmación
    ↓
GameManager.CancelGame()
    ↓
SessionRecorder.CancelSession()
    ↓
Vuelta al menú principal
```

Una partida cancelada no genera un archivo JSON.

## 5. Configuración de la partida

Actualmente se pueden configurar:

- número máximo de objetivos;
- tamaño de los objetivos.

El tamaño se representa internamente mediante un multiplicador:

- Small → 0.75
- Medium → 1.0
- Large → 1.25

La configuración se fija antes de iniciar la sesión y no cambia durante la partida.

## 6. Registro de datos y telemetría

El registro de una sesión comienza al iniciar la partida mediante SessionRecorder.StartSession().

Al iniciar la sesión, GameManager proporciona a SessionRecorder el identificador UUID del jugador seleccionado.
Este identificador se mantiene asociado a la sesión durante toda la partida y se incorpora al archivo JSON generado al finalizar.

A partir de ese momento se registran:

- configuración utilizada;
- objetivos generados;
- momento de aparición y desaparición de cada objetivo;
- posición de los objetivos;
- resultado de cada objetivo;
- tiempo de reacción;
- todos los clics realizados;
- posición de cada clic;
- relación entre clic y objetivo cuando existe.

Todos los eventos temporales utilizan como referencia el comienzo de la sesión.

Los tiempos relativos se calculan utilizando Time.time, por lo que quedan afectados por Time.timeScale. Como consecuencia, el tiempo transcurrido mientras una partida está pausada no se incorpora a:

- spawnTimeMs;
- despawnTimeMs;
- reactionTimeMs;
- timeMs de los clics.

La fecha y hora real de creación de la sesión se registra de forma independiente utilizando UTC.

Al finalizar normalmente una partida, SessionRecorder.EndSession() serializa la información y genera un archivo JSON.

Los archivos se almacenan utilizando Application.persistentDataPath.

Cuando una partida es cancelada, se ejecuta CancelSession() y los datos de esa sesión se descartan sin generar ningún archivo.

## 7. Contrato de datos

La información generada durante una partida se representa mediante tres estructuras principales:

### SessionData

Representa una sesión completa.

Su estructura general es:

```text
SessionData
├── schemaVersion
├── sessionId
├── playerId
├── timestamp
├── maxTargets
├── targetLifetimeSeconds
├── targetSize
├── targets[]
└── clicks[]
```
El campo `playerId` almacena el identificador UUID del jugador seleccionado, recuperado desde el backend antes de iniciar la partida.
Este identificador permite relacionar distintas sesiones con un mismo jugador, incluso cuando se han generado en diferentes ejecuciones del juego.

Ejemplo:

```json
{
    "playerId": "550e8400-e29b-41d4-a716-446655440000"
}
```

El identificador se almacena como una cadena de texto. Su valor procede de PostgreSQL y no se genera en Unity.

`targetSize` almacena el multiplicador aplicado al tamaño de los objetivos durante la sesión.

### TargetData

Representa cada objetivo generado.

```text
TargetData
├── targetId
├── spawnTimeMs
├── despawnTimeMs
├── targetX
├── targetY
├── result
└── reactionTimeMs
```

El campo result indica si el objetivo terminó mediante:

```text
hit
timeout
```

Cuando un objetivo expira, reactionTimeMs se almacena como null.

### ClickData

Representa cada clic realizado durante la sesión.

```text
ClickData
├── timeMs
├── posX
├── posY
├── hit
└── targetId
```

Cuando el clic no alcanza ningún objetivo:

```
{
  "hit": false,
  "targetId": null
}
```

Coordenadas

Las posiciones de objetivos y clics se almacenan mediante coordenadas normalizadas entre 0 y 1.

Esto permite que los datos sean independientes de la resolución de pantalla y facilita análisis posteriores como:

mapas de calor;

distribución espacial de clics;

comparación entre posición del objetivo y posición del clic.

El contrato completo se valida mediante el JSON Schema mantenido en la carpeta de pruebas del proyecto.

## 8. Decisiones técnicas relevantes

### Separación entre lógica y UI

MenuManager controla navegación y visibilidad.
GameManager mantiene el estado real de la partida.
HUDController y GameSummaryUI únicamente representan datos.

### Uso de eventos

Se utilizan eventos cuando una clase necesita comunicar que algo ha ocurrido sin depender directamente de los sistemas que reaccionan.

Ejemplos:

```text
TargetManager → OnTargetHit
TargetManager → OnTargetTimeout
TargetManager → OnTargetSpawned
GameManager → OnGameEnded
```

Las llamadas directas se mantienen cuando existe una operación concreta y obligatoria, como el registro de un clic en SessionRecorder.

### Cancelación de sesiones

Una partida cancelada no se considera una sesión válida y no genera archivo JSON.

### Temporización

Se utiliza Time.time para los tiempos relativos del juego, evitando que las pausas afecten a los datos registrados.

### Posiciones normalizadas

Las posiciones se registran en coordenadas normalizadas para evitar dependencia de la resolución.

### Serialización

Se utiliza Newtonsoft.Json para permitir valores null.

### Comunicación con el backend

Unity se comunica con el backend mediante peticiones HTTP utilizando UnityWebRequest y JSON como formato de intercambio de datos.

Las peticiones se ejecutan mediante corrutinas y callbacks, permitiendo separar la comunicación con el servidor de la lógica de los menús.

Unity no accede directamente a PostgreSQL.

### Gestión de jugadores

Se separan las responsabilidades de comunicación, gestión de jugadores e interfaz entre PlayerApiClient, PlayerManager y MenuManager.

Los jugadores se identifican mediante un UUID persistente generado por PostgreSQL. Este identificador permite asociar las sesiones a un jugador sin depender de su nombre.

Las validaciones locales mejoran la experiencia del usuario, mientras que el backend y PostgreSQL mantienen la responsabilidad de validar los datos y garantizar su integridad.

### Configuración del backend

La dirección base del backend y el tiempo máximo de espera se configuran mediante el Inspector de Unity.

La dirección utilizada en el entorno de desarrollo es `http://127.0.0.1:8000`, con un timeout inicial de 10 segundos.

La configuración externa de la dirección del backend se incorporará en un desarrollo posterior.

## 9. Pruebas y validación

Las comprobaciones principales del componente incluyen:

- navegación completa entre pantallas;
- inicio y finalización de partidas;
- generación correcta de objetivos;
- hits y timeouts;
- clics fallidos;
- aplicación de configuración;
- pausa y reanudación;
- cancelación sin exportar sesión;
- actualización del HUD;
- coherencia del resumen final;
- generación correcta del JSON;
- partidas consecutivas sin contaminación de estado;
- creación y consulta de jugadores mediante la API;
- validación de nombres y gestión de jugadores duplicados;
- gestión de errores de conexión con el backend;
- gestión de errores por indisponibilidad de PostgreSQL;
- navegación de los menús condicionada al resultado de las peticiones;
- selección de jugadores existentes;
- rechazo del inicio de partidas sin un jugador válido;
- asociación del UUID persistente a los JSON generados;
- partidas consecutivas con el mismo jugador;
- cambio de jugador entre partidas;
- conservación del identificador del jugador entre distintas ejecuciones.

Las pruebas detalladas y evidencias se registran en las tareas correspondientes del proyecto.

## 10. Limitaciones actuales

- **Autenticación:** la selección de jugadores se realiza mediante su nombre, sin contraseñas ni mecanismos de autenticación.
- **Persistencia de partidas:** únicamente se almacenan los perfiles de jugadores en PostgreSQL.
- **Exportación JSON local:** las sesiones se exportan como archivos locales y todavía no se envían automáticamente al backend.
- **Configuración de conexión:** la dirección del backend se configura desde el Inspector de Unity. No existe todavía un archivo de configuración externo.
- **Integración web:** la aplicación web todavía no está conectada al backend ni al videojuego.
- **Feedback sonoro:** pendiente de implementación.

## 11. Integración actual y futura

Actualmente, Unity se comunica con el backend para crear y consultar jugadores persistentes.

```text
Unity
    ↕ HTTP / JSON
Backend
    ↕ SQL
PostgreSQL
```

Las sesiones generadas se asocian al UUID del jugador seleccionado y se exportan localmente como archivos JSON.

La arquitectura objetivo ampliará esta comunicación para permitir el envío automático de las sesiones, su almacenamiento, análisis y visualización.

```text
Unity
    ↓
API / Backend
    ↓
Base de datos
    ↓
Analytics
    ↓
Aplicación web
```

Unity no accederá directamente a la base de datos. La comunicación y la persistencia se centralizan a través del backend.

## 12. Criterio de mantenimiento

Este documento debe reflejar el estado técnico actual del componente Unity.

Debe actualizarse cuando se produzcan cambios relevantes en:

- arquitectura;
- responsabilidades de los scripts;
- flujo de ejecución;
- configuración;
- contrato de datos;
- telemetría;
- integración con otros componentes;
- decisiones técnicas relevantes.

No es necesario registrar aquí la evolución de cada Iteración o versión.

El histórico de avances por versión se mantiene en Notion y no debe duplicarse en este documento.