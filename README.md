# Unitree Robot API

REST API backend para el control de robots Unitree (Go2 y G1) desde aplicaciones móviles. Sirve como capa de abstracción sobre el SDK de Unitree, exponiendo endpoints estandarizados para autenticación, conexión, movimiento, acciones y estado del robot.

## Estructura del proyecto

```
unitree_robot_api/
├── app/
│   ├── adapters/
│   │   ├── g1_adapter.py       # Adaptador para el robot humanoide G1
│   │   ├── go2_adapter.py      # Adaptador para el robot cuadrúpedo Go2
│   │   └── mock_adapter.py     # Adaptador mock para desarrollo sin hardware
│   ├── routers/
│   │   ├── auth.py             # Endpoints de registro y login (JWT)
│   │   ├── connection.py       # Endpoints de conexión/desconexión
│   │   ├── motion.py           # Endpoints de movimiento
│   │   ├── actions.py          # Endpoints de acciones
│   │   └── status.py           # Endpoint de estado
│   ├── services/
│   │   └── robot_service.py    # Servicio central con estado del robot
│   ├── config.py               # Configuración vía Pydantic Settings
│   ├── deps.py                 # Inyección de dependencias + validación JWT
│   ├── errors.py               # Excepciones personalizadas
│   ├── main.py                 # Punto de entrada de la aplicación FastAPI
│   ├── port.py                 # Interfaz abstracta IRobotGateway
│   ├── schemas.py              # Modelos de request/response
│   └── user_store.py           # Store de usuarios en JSON (users.json)
├── Dockerfile
├── docker-compose.yml
├── openapi.json                # Spec OpenAPI 3.1 exportado
├── swagger.html                # Swagger UI standalone (sin servidor)
└── requirements.txt
```

## Tecnologías

- **FastAPI** — framework web async
- **Uvicorn** — servidor ASGI
- **Pydantic v2** — validación de datos y configuración
- **python-jose** — generación y validación de JWT
- **passlib / bcrypt** — hash de contraseñas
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

| Variable              | Default               | Descripción                                        |
|-----------------------|-----------------------|----------------------------------------------------|
| `USE_MOCK`            | `true`                | Usa el adaptador mock en lugar del SDK real        |
| `PORT`                | `8000`                | Puerto en que escucha el servidor                  |
| `NETWORK_INTERFACE`   | `eth0`                | Interfaz de red para la comunicación DDS           |
| `AUTH_USERNAME`       | `admin`               | Usuario por defecto (se crea al iniciar si no hay ninguno) |
| `AUTH_EMAIL`          | `admin@example.com`   | Email del usuario por defecto                      |
| `AUTH_PASSWORD`       | `changeme`            | Contraseña del usuario por defecto                 |
| `JWT_SECRET_KEY`      | `changeme-secret`     | Clave para firmar los tokens JWT (**cambiar en producción**) |
| `JWT_EXPIRE_MINUTES`  | `60`                  | Duración del token en minutos                      |
| `USERS_FILE`          | `users.json`          | Archivo donde se persisten los usuarios registrados |

**Ejemplo `.env` para producción:**
```env
USE_MOCK=false
NETWORK_INTERFACE=eth0
AUTH_USERNAME=admin
AUTH_EMAIL=admin@robot.local
AUTH_PASSWORD=una-contrasena-segura
JWT_SECRET_KEY=clave-secreta-larga-y-aleatoria
JWT_EXPIRE_MINUTES=120
```

## Autenticación

Todos los endpoints de robot (conexión, movimiento, acciones, estado) requieren un **Bearer token JWT**.

El flujo es:

```
1. POST /auth/register  →  crea una cuenta
2. POST /auth/token     →  obtiene un JWT
3. GET/POST /...        →  usa el JWT en el header Authorization
```

### 1. Registrar un usuario

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "horacio", "email": "h@example.com", "password": "mipassword"}'
```

Respuesta `201`:
```json
{ "username": "horacio", "email": "h@example.com" }
```

> Al iniciar el servidor por primera vez se crea automáticamente el usuario definido por `AUTH_USERNAME` / `AUTH_EMAIL` / `AUTH_PASSWORD` si no existe ningún usuario.

### 2. Obtener un token

El campo `identifier` acepta **username o email** indistintamente.

```bash
# Login con username
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"identifier": "horacio", "password": "mipassword"}'

# Login con email
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"identifier": "h@example.com", "password": "mipassword"}'
```

Respuesta `200`:
```json
{ "access_token": "eyJhbGci...", "token_type": "bearer" }
```

### 3. Usar el token

Incluir el token en el header `Authorization` de todas las llamadas:

```bash
export TOKEN="eyJhbGci..."

curl http://localhost:8000/status \
  -H "Authorization: Bearer $TOKEN"
```

## Endpoints

### Autenticación (públicos)

| Método | Ruta              | Descripción                              |
|--------|-------------------|------------------------------------------|
| POST   | `/auth/register`  | Registra un nuevo usuario                |
| POST   | `/auth/token`     | Login con username o email → JWT         |

### Conexión 🔒

| Método | Ruta          | Descripción                              |
|--------|---------------|------------------------------------------|
| POST   | `/connect`    | Conecta al robot (tipo `go2` o `g1`)     |
| POST   | `/disconnect` | Desconecta el robot                      |
| GET    | `/status`     | Devuelve el estado actual de la conexión |

**Ejemplo `POST /connect`:**
```json
{
  "robot_type": "go2"
}
```

> `network_interface` es opcional. Si se omite, se usa el valor de `NETWORK_INTERFACE` (por defecto `eth0`).

### Movimiento 🔒

| Método | Ruta           | Body                        | Descripción                                   |
|--------|----------------|-----------------------------|-----------------------------------------------|
| POST   | `/move`        | `{vx, vy, vyaw}`            | Envía velocidades lineales/angulares          |
| POST   | `/stop`        | —                           | Detiene el movimiento                         |
| POST   | `/standup`     | —                           | Se pone de pie / erguido                      |
| POST   | `/sitdown`     | —                           | Se sienta / agacha                            |
| POST   | `/damp`        | —                           | Modo amortiguado (todos los motores flojos)   |
| POST   | `/handstand`   | `{"enable": true/false}`    | Parado en manos                               |
| POST   | `/freebound`   | `{"enable": true/false}`    | Modo salto libre                              |
| POST   | `/freeavoid`   | `{"enable": true/false}`    | Modo evasión libre                            |
| POST   | `/walkupright` | `{"enable": true/false}`    | Caminar erguido (G1)                          |
| POST   | `/crossstep`   | `{"enable": true/false}`    | Paso cruzado                                  |
| POST   | `/freejump`    | `{"enable": true/false}`    | Salto libre                                   |

**Ejemplo `POST /move`:**
```json
{ "vx": 0.3, "vy": 0.0, "vyaw": 0.5 }
```

Rangos válidos: `vx`, `vy` en `[-1.0, 1.0]` — `vyaw` en `[-π, π]`.

### Acciones 🔒

| Método | Ruta                    | Descripción                              |
|--------|-------------------------|------------------------------------------|
| GET    | `/actions`              | Lista las acciones disponibles del robot |
| POST   | `/action/{action_name}` | Ejecuta una acción por nombre            |

**Acciones disponibles por robot:**

- **Go2**: `hello`, `stretch`, `dance1`, `dance2`, `heart`, `flips`, `balance_stand`, `recovery_stand`
- **G1 (loco)**: `wave_hand`, `wave_hand_turn`, `shake_hand`, `high_stand`, `low_stand`
- **G1 (arms)**: `release_arm`, `shake_hand_arm`, `high_five`, `hug`, `clap` (y más, índices 0–15)

## Flujo de prueba completo

```bash
# 1. Levantar el servidor
uvicorn app.main:app --reload

# 2. Registrar usuario (o usar el admin creado por defecto)
curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"1234"}' | jq

# 3. Obtener token
TOKEN=$(curl -s -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"identifier":"test","password":"1234"}' | jq -r .access_token)

# 4. Verificar estado
curl -s http://localhost:8000/status \
  -H "Authorization: Bearer $TOKEN" | jq

# 5. Conectar robot (mock)
curl -s -X POST http://localhost:8000/connect \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"robot_type":"go2"}' | jq

# 6. Listar acciones disponibles
curl -s http://localhost:8000/actions \
  -H "Authorization: Bearer $TOKEN" | jq

# 7. Ejecutar una acción
curl -s -X POST http://localhost:8000/action/hello \
  -H "Authorization: Bearer $TOKEN" | jq

# 8. Mover el robot
curl -s -X POST http://localhost:8000/move \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"vx":0.3,"vy":0.0,"vyaw":0.0}' | jq

# 9. Detener
curl -s -X POST http://localhost:8000/stop \
  -H "Authorization: Bearer $TOKEN" | jq

# 10. Desconectar
curl -s -X POST http://localhost:8000/disconnect \
  -H "Authorization: Bearer $TOKEN" | jq
```

## Documentación interactiva

Con el servidor corriendo:

| URL | Descripción |
|-----|-------------|
| `http://localhost:8000/docs` | Swagger UI interactivo (botón **Authorize** para el Bearer token) |
| `http://localhost:8000/redoc` | ReDoc (documentación estática) |
| `http://localhost:8000/openapi.json` | Spec OpenAPI 3.1 en vivo |

Sin servidor: abrir `swagger.html` en el browser (requiere internet para los assets CDN).

## Arquitectura

```
Cliente HTTP
     │
     ▼
  FastAPI Routers
  ├── /auth/*          (público)
  └── /connect, /status, /move, ...  (requieren Bearer JWT)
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

## Códigos de error HTTP

| Código | Situación                                           |
|--------|-----------------------------------------------------|
| 401    | Token ausente, inválido o expirado / credenciales incorrectas |
| 404    | Acción no soportada por el tipo de robot            |
| 409    | Robot ya conectado / Robot no conectado             |
| 409    | Username o email ya registrado                      |
| 503    | El SDK retornó un código de error                   |
