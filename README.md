# Unitree Robot API

REST API backend para el control de robots Unitree (Go2 y G1) desde aplicaciones móviles. Sirve como capa de abstracción sobre el SDK de Unitree, exponiendo endpoints estandarizados para conexión, movimiento, acciones y estado del robot.

## Estructura del proyecto

```
unitree_robot_api/
├── app/
│   ├── adapters/
│   │   ├── g1_adapter.py       # Adaptador para el robot humanoide G1
│   │   ├── go2_adapter.py      # Adaptador para el robot cuadrúpedo Go2
│   │   └── mock_adapter.py     # Adaptador mock para desarrollo sin hardware
│   ├── routers/
│   │   ├── connection.py       # Endpoints de conexión/desconexión
│   │   ├── motion.py           # Endpoints de movimiento
│   │   ├── actions.py          # Endpoints de acciones
│   │   └── status.py           # Endpoint de estado
│   ├── services/
│   │   └── robot_service.py    # Servicio central con estado del robot
│   ├── config.py               # Configuración vía Pydantic Settings
│   ├── deps.py                 # Inyección de dependencias
│   ├── errors.py               # Excepciones personalizadas
│   ├── main.py                 # Punto de entrada de la aplicación FastAPI
│   ├── port.py                 # Interfaz abstracta IRobotGateway
│   └── schemas.py              # Modelos de request/response
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Tecnologías

- **FastAPI** — framework web async
- **Uvicorn** — servidor ASGI
- **Pydantic v2** — validación de datos y configuración
- **Unitree SDK v2** (`unitree_sdk2py`) — comunicación con el hardware
- **Docker / Docker Compose** — contenedorización

## Requisitos

- Python 3.11+
- (Opcional) SDK de Unitree instalado localmente para uso con hardware real

## Instalación y ejecución

### Modo desarrollo (sin hardware)

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Por defecto `USE_MOCK=true`, por lo que no se requiere hardware.

### Con Docker Compose

```bash
# Mock (desarrollo)
docker-compose up

# Hardware real
USE_MOCK=false docker-compose up
```

> El `docker-compose.yml` usa `network_mode: host` para que el SDK pueda comunicarse vía multicast UDP con el robot.

## Configuración

Las variables de entorno pueden definirse en un archivo `.env` o directamente en el entorno:

| Variable            | Default  | Descripción                                  |
|---------------------|----------|----------------------------------------------|
| `USE_MOCK`          | `true`   | Usa el adaptador mock en lugar del SDK real  |
| `PORT`              | `8000`   | Puerto en que escucha el servidor            |
| `NETWORK_INTERFACE` | `eth0`   | Interfaz de red para la comunicación DDS     |

## Endpoints

### Conexión

| Método | Ruta          | Descripción                              |
|--------|---------------|------------------------------------------|
| POST   | `/connect`    | Conecta al robot (tipo `go2` o `g1`)     |
| POST   | `/disconnect` | Desconecta el robot                      |
| GET    | `/status`     | Devuelve el estado actual de la conexión |

**Ejemplo `POST /connect`:**
```json
{
  "robot_type": "go2",
  "network_interface": "eth0"
}
```

### Movimiento

| Método | Ruta        | Descripción                                      |
|--------|-------------|--------------------------------------------------|
| POST   | `/move`     | Envía velocidades lineales/angulares al robot    |
| POST   | `/stop`     | Detiene el movimiento                            |
| POST   | `/standup`  | Hace que el robot se ponga de pie / erguido      |
| POST   | `/sitdown`  | Hace que el robot se siente / agache             |

**Ejemplo `POST /move`:**
```json
{
  "vx": 0.3,
  "vy": 0.0,
  "vyaw": 0.5
}
```

Rangos válidos: `vx`, `vy` en `[-1.0, 1.0]` — `vyaw` en `[-π, π]`.

### Acciones

| Método | Ruta                     | Descripción                              |
|--------|--------------------------|------------------------------------------|
| GET    | `/actions`               | Lista las acciones disponibles del robot |
| POST   | `/action/{action_name}`  | Ejecuta una acción por nombre            |

**Acciones disponibles por robot:**

- **Go2**: `hello`, `stretch`, `dance1`, `dance2`, `heart`, `flips`, `balance_stand`, `recovery_stand`
- **G1 (loco)**: `wave_hand`, `wave_hand_turn`, `shake_hand`, `high_stand`, `low_stand`
- **G1 (arms)**: `release_arm`, `shake_hand_arm`, `high_five`, `hug`, `clap` (y más, índices 0–15)

## Arquitectura

La API sigue el patrón **Adapter/Gateway**:

```
Cliente HTTP
     │
     ▼
  FastAPI Routers
     │
     ▼
  RobotService  (estado, thread-safety con locks)
     │
     ▼
  IRobotGateway  (interfaz abstracta)
   ├── Go2Adapter   (SportClient)
   ├── G1Adapter    (LocoClient + G1ArmActionClient)
   └── MockAdapter  (respuestas hardcodeadas para tests)
```

Las llamadas bloqueantes del SDK se ejecutan en un `ThreadPoolExecutor` para no bloquear el event loop de asyncio.

## Errores HTTP

| Código | Situación                                     |
|--------|-----------------------------------------------|
| 409    | Robot ya conectado / Robot no conectado       |
| 404    | Acción no soportada por el tipo de robot      |
| 503    | El SDK retornó un código de error             |

## Documentación interactiva

Con el servidor corriendo, acceder a:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
