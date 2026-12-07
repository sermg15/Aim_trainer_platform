# Componente Unity

## 1. Información general

Unity 2020.3.33f1
unity_game/AimTrainer

## 2. Objetivo del componente

El componente Unity implementa el videojuego Aim Trainer.

Sus responsabilidades principales son:

- ejecutar las sesiones de entrenamiento;
- gestionar objetivos e interacción del jugador;
- aplicar la configuración seleccionada;
- mostrar información de la partida mediante HUD y menús;
- registrar la telemetría generada;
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
- notificar la finalización de la partida mediante OnGameEnded.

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

No controla el estado interno de la partida, responsabilidad que pertenece a GameManager.

### GameSettings

Representa los parámetros seleccionados antes de comenzar una partida.

Actualmente contiene:

- número máximo de objetivos;
- multiplicador de tamaño de los objetivos.

## 4. Flujo de ejecución
Una partida comienza desde la pantalla de configuración.

```
Configuración
    ↓
MenuManager.StartGame()
    ↓
GameManager.StartGame()
    ↓
Inicialización de GameData
    ↓
SessionRecorder.StartSession()
    ↓
TargetManager.StartGame()
    ↓
Spawn de objetivos
```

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

targetSize almacena el multiplicador aplicado al tamaño de los objetivos durante la sesión.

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
- partidas consecutivas sin contaminación de estado.

Las pruebas detalladas y evidencias se registran en las tareas correspondientes del proyecto.

## 10. Limitaciones actuales

Las limitaciones que tiene ahora mismo la aplicación, que se irán subsanando con el desarrollo de las siguientes iteraciones, son:

- PlayerId todavía provisional: no detecta el usuario registrado actualmente. Se usa uno por defecto siempre en todas las pruebas. 
- JSON local: se guarda en una carpeta local. No se envía a una base de datos como se quiere hacer en un futuro. 
- Sin backend: no hay base de datos donde guardar toda la información. 
- Sin persistencia centralizada
- Sin envío automático
- Sin integración web: de momento no se pueden ver los datos de la web. No redirige el juego a esta. 
- Feedback sonoro todavía pendiente

## 11. Integración futura

Actualmente Unity exporta las sesiones localmente como archivos JSON.

La arquitectura objetivo sustituirá progresivamente este paso manual por el envío de las sesiones al backend:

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

Unity no accederá directamente a la base de datos. La comunicación y la persistencia se centralizarán a través del backend.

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