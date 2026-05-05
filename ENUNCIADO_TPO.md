# Trabajo Práctico Obligatorio
## Control de Robot Unitree desde Aplicación Móvil




## Descripción general

Desarrollar una aplicación móvil en **React Native** que permita controlar un robot Unitree (Go2 o G1) a través de una **API REST** provista por la cátedra.

La API ya está construida y disponible en un servidor dentro de la red del laboratorio.

---



## Endpoints disponibles

| Método | Endpoint | Descripción |
|---|---|---|
| `POST` | `/connect` | Conectarse al robot |
| `POST` | `/disconnect` | Desconectarse |
| `GET` | `/status` | Estado actual de la conexión |
| `POST` | `/move` | Enviar comando de movimiento |
| `POST` | `/stop` | Detener el robot |
| `POST` | `/standup` | Ordenar al robot que se pare |
| `POST` | `/sitdown` | Ordenar al robot que se siente |
| `GET` | `/actions` | Listar acciones disponibles |
| `POST` | `/action/{nombre}` | Ejecutar una acción |

### Ejemplos de uso con Axios

**Conectarse:**
```js
const response = await axios.post(`${BASE_URL}/connect`, {
  robot_type: "go2",
  network_interface: "eth0"
});
// response.data → { success: true, robot_type: "go2", connected_at: "..." }
```

**Mover hacia adelante:**
```js
await axios.post(`${BASE_URL}/move`, { vx: 0.3, vy: 0.0, vyaw: 0.0 });
```

**Listar y ejecutar acciones:**
```js
const { data } = await axios.get(`${BASE_URL}/actions`);
// data.actions → ["hello", "dance1", "dance2", ...]

await axios.post(`${BASE_URL}/action/dance1`);
```

**Manejo de errores:**
```js
try {
  await axios.post(`${BASE_URL}/standup`);
} catch (error) {
  if (error.response?.status === 409) {
    Alert.alert("Error", "El robot no está conectado");
  } else if (error.response?.status === 503) {
    Alert.alert("Error", "Error en el robot: " + error.response.data.sdk_code);
  }
}
```

---

## Funcionalidades obligatorias

La aplicación debe implementar **todas** las siguientes pantallas y funciones:

### 1. Pantalla de conexión

- Selector del tipo de robot: `go2` (cuadrúpedo) o `g1` (humanoide)
- **Diferenciación visual por robot:** UI diferente o íconos distintos según Go2 o G1 
- Campo de texto para la interfaz de red (valor por defecto: `eth0`)
- Botón **"Conectar"** → llama a `POST /connect`
- Botón **"Desconectar"** → llama a `POST /disconnect`
- Indicador visual del estado actual: conectado / desconectado / error
- **Pantalla de diagnóstico:** muestra el JSON completo de `GET /status` en pantalla
- **Manejo de reconexión:** detecta pérdida de estado e intenta reconectar automáticamente

### 2. Pantalla de control de movimiento

- Habilitada solo si el robot está conectado
- Controles direccionales: adelante, atrás, izquierda, derecha → `POST /move` con los valores de `vx`, `vy`, `vyaw` correspondientes
- Botón **"Detener"** → `POST /stop`
- Botón **"Pararse"** → `POST /standup`
- Botón **"Sentarse"** → `POST /sitdown`
- Feedback visual del resultado de cada acción (éxito / error)
- **Joystick virtual:** control continuo de movimiento con `vx`, `vy`, `vyaw` variables según la posición del joystick 
### 3. Pantalla de acciones

- Al conectar el robot, cargar la lista de acciones disponibles → `GET /actions`
- Mostrar las acciones como lista o grilla de botones
- Al presionar una acción → `POST /action/{nombre}`
- Mostrar feedback visual del resultado
- **Historial de comandos:** lista de las últimas acciones enviadas con timestamp

### 4. Estado global de conexión

- Consultar `GET /status` al iniciar la app
- Mostrar el estado de conexión en todas las pantallas (por ejemplo en el header)




---

## Entrega

- Repositorio público en GitHub con el código fuente
- Archivo `README.md` con instrucciones para correr la app y la URL de la API usada
- Demo en vivo durante la clase de entrega


