# Miniproyecto – Inventario de Tienda (API REST con py4web)

Prototipo de aplicación con **API REST** (JSON sobre HTTP) construido con **py4web**.
Modelo de negocio: inventario de una tienda (productos, precios y stock).

**Cumplimiento de la práctica**

| Requisito | Cómo se cumple |
|---|---|
| Técnica webservice / API REST / websockets | API REST con `GET`, `POST`, `PUT`, `DELETE` y respuestas JSON |
| Parámetros de configuración del servidor que cambian el comportamiento | `apps/inventario/config.json` (ver sección *Configuración*) |
| Interfaz de usuario con entrada y salida manual de datos | Página web con formulario, tabla, búsqueda y panel de configuración |
| Código con comentarios detallados | Todos los archivos `.py`, `.js`, `.html` están comentados |

## 1. Estructura

```
proyecto/
├── README.md
├── requirements.txt
└── apps/                      <- carpeta que py4web ejecuta
    ├── __init__.py
    └── inventario/            <- nuestra aplicación
        ├── __init__.py        (carga los controladores)
        ├── settings.py        (lectura/escritura de la configuración)
        ├── config.json        (se crea solo al primer arranque)
        ├── common.py          (base de datos SQLite y tabla producto)
        ├── controllers.py     (rutas de la API REST y de la página)
        ├── pruebas_automaticas.py (script opcional de pruebas)
        ├── templates/index.html
        └── static/app.js, estilos.css
```

## 2. Instrucciones de despliegue

Requisito: **Python 3.8 o superior** (https://www.python.org). En Windows, marcar *"Add Python to PATH"* al instalar.

1. Descomprimir el .zip y abrir una terminal (CMD/PowerShell en Windows) dentro de la carpeta `proyecto`.
2. Crear y activar un entorno virtual (recomendado):
   - Windows: `python -m venv venv` y luego `venv\Scripts\activate`
   - Linux/Mac: `python3 -m venv venv` y luego `source venv/bin/activate`
3. Instalar dependencias: `pip install -r requirements.txt`
4. Iniciar el servidor: `py4web run apps`
5. Abrir en el navegador: **http://127.0.0.1:8000/inventario/index**

Para detener el servidor: `Ctrl + C`. La base de datos (SQLite) se crea sola en `apps/inventario/databases/`.
Si el puerto 8000 está ocupado: `py4web run apps --port 8080` (y usar ese puerto en las URLs).

Referencia de instalación en Windows: https://py4web-tutoriales.blogspot.com/2025/07/instalando-py4web-en-windows-o.html

## 3. Instrucciones de uso

**Desde la interfaz web** (`/inventario/index`):

- **Crear producto**: completar *Nombre, Categoría, Precio, Stock* y pulsar **Guardar**.
- **Editar**: botón **Editar** en la fila; el formulario se llena, cambiar datos y **Guardar**.
- **Eliminar**: botón **Eliminar** y confirmar.
- **Buscar**: escribir en el cuadro de búsqueda (filtra por nombre mientras se escribe).
- **Estadísticas**: las tarjetas superiores muestran productos, unidades, valor total y productos con bajo stock.
- **Configuración**: panel "Configuración del servidor", cambiar valores y **Aplicar configuración**.
  Si `REQUIERE_API_KEY` está activo, escribir la clave en el campo "Mi API key".

**Endpoints de la API** (prefijo `http://127.0.0.1:8000/inventario`):

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/productos?q=texto&categoria=X` | Lista productos (filtros opcionales) |
| GET | `/api/productos/<id>` | Un producto |
| POST | `/api/productos` | Crea producto. Body: `{"nombre":"..","categoria":"..","precio":0,"stock":0}` |
| PUT | `/api/productos/<id>` | Modifica los campos enviados |
| DELETE | `/api/productos/<id>` | Elimina producto |
| GET | `/api/estadisticas` | Resumen del inventario |
| GET | `/api/config` | Ver parámetros del servidor |
| PUT | `/api/config` | Cambiar parámetros en caliente |

Códigos HTTP: 200 OK, 201 creado, 400 datos inválidos, 401 API key incorrecta, 404 no existe, 409 límite alcanzado, 503 mantenimiento.

## 4. Configuración del servidor (`apps/inventario/config.json`)

| Parámetro | Por defecto | Efecto sobre el comportamiento |
|---|---|---|
| `STOCK_MINIMO` | 5 | Un producto con `stock <= STOCK_MINIMO` se marca **BAJO STOCK** (en la tabla y en estadísticas) |
| `MAX_PRODUCTOS` | 20 | Al llegar a este número, crear más productos devuelve **409** |
| `REQUIERE_API_KEY` | false | Si es true, POST/PUT/DELETE exigen la cabecera `X-API-KEY` (si no, **401**) |
| `API_KEY` | clave-secreta-123 | Clave esperada cuando `REQUIERE_API_KEY` es true |
| `MODO_MANTENIMIENTO` | false | Si es true, todas las escrituras devuelven **503** |

Se pueden cambiar editando el archivo (y reiniciando) o con `PUT /api/config` / el panel web (efecto inmediato y se guarda en el archivo).

## 5. Instrucciones para pruebas manuales

Con el servidor iniciado, usar la interfaz web (opción A) o `curl` (opción B; en Windows PowerShell usar `curl.exe`, y las comillas del JSON pueden requerir escape).

### A) Desde la interfaz web

| # | Acción | Resultado esperado |
|---|---|---|
| 1 | Abrir `/inventario/index` | Se ve la tabla vacía y las estadísticas en 0 |
| 2 | Crear "Mouse", precio 12.5, stock 10 | Mensaje verde "Producto creado"; aparece en la tabla con estado OK |
| 3 | Crear "Teclado", precio 30, stock 3 | Aparece con estado **BAJO STOCK** (3 ≤ 5) |
| 4 | Guardar con el nombre vacío | Mensaje rojo "(400) El campo 'nombre' es obligatorio" |
| 5 | Editar "Mouse" y poner stock 4 | Cambia a BAJO STOCK |
| 6 | Poner `STOCK_MINIMO` = 2 y Aplicar | Ninguno aparece ya como BAJO STOCK |
| 7 | Poner `MAX_PRODUCTOS` = 2 y Aplicar; intentar crear un 3.º producto | Mensaje "(409) Límite de productos alcanzado" |
| 8 | Marcar `REQUIERE_API_KEY` y Aplicar; luego intentar eliminar un producto sin escribir la clave | "(401) API key inválida..." |
| 9 | Escribir `clave-secreta-123` en "Mi API key" y eliminar | Se elimina correctamente |
| 10 | Marcar `MODO_MANTENIMIENTO` y Aplicar; intentar crear | "(503) Servidor en modo mantenimiento" |
| 11 | Desmarcar mantenimiento y Aplicar | Vuelve a permitir escrituras |
| 12 | Escribir parte de un nombre en el buscador | La tabla se filtra |

### B) Desde la terminal con curl

```bash
B=http://127.0.0.1:8000/inventario
curl -X POST $B/api/productos -H "Content-Type: application/json" -d '{"nombre":"Mouse","precio":12.5,"stock":10}'   # 201
curl $B/api/productos                                                                                                 # 200 lista
curl -X PUT $B/api/productos/1 -H "Content-Type: application/json" -d '{"stock":3}'                                   # 200, bajo_stock=true
curl $B/api/estadisticas                                                                                              # 200
curl -X PUT $B/api/config -H "Content-Type: application/json" -d '{"STOCK_MINIMO":2}'                                 # 200
curl -X DELETE $B/api/productos/1                                                                                     # 200
curl $B/api/productos/999                                                                                             # 404
```

### C) Script automático (opcional)

Con el servidor corriendo, en otra terminal: `python apps/inventario/pruebas_automaticas.py`
Debe mostrar `[OK]` en todas las líneas.
