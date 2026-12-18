# -*- coding: utf-8 -*-
"""
CONTROLADORES: aquí se definen las rutas de la API REST y la página web.

API REST de productos (JSON). Prefijo: /inventario
  GET    /api/productos          -> lista (filtros opcionales ?q=texto&categoria=X)
  GET    /api/productos/<id>     -> un producto
  POST   /api/productos          -> crea producto   (body JSON)
  PUT    /api/productos/<id>     -> modifica producto (body JSON)
  DELETE /api/productos/<id>     -> elimina producto
  GET    /api/estadisticas       -> resumen del inventario
  GET    /api/config             -> ver parámetros del servidor
  PUT    /api/config             -> cambiar parámetros del servidor en caliente

Códigos HTTP usados:
  200 OK | 201 Creado | 400 Datos inválidos | 401 Sin autorización
  404 No existe | 409 Conflicto (límite alcanzado) | 503 Mantenimiento
"""
from py4web import action, request, response, URL
from .common import db
from .settings import CONFIG, guardar_config, DEFAULTS


# ----------------------------------------------------------------------------
# FUNCIONES AUXILIARES
# ----------------------------------------------------------------------------
def error(codigo, mensaje):
    """Devuelve una respuesta de error en JSON con el código HTTP indicado."""
    response.status = codigo
    return {"ok": False, "error": mensaje}


def producto_a_dict(fila):
    """
    Convierte una fila de la BD en un diccionario JSON.
    Aquí se aplica el PARÁMETRO DE CONFIGURACIÓN STOCK_MINIMO:
    el campo calculado 'bajo_stock' cambia según el valor configurado.
    """
    return {
        "id": fila.id,
        "nombre": fila.nombre,
        "categoria": fila.categoria,
        "precio": fila.precio,
        "stock": fila.stock,
        "bajo_stock": fila.stock <= CONFIG["STOCK_MINIMO"],
    }


def validar_escritura():
    """
    Verifica las reglas de configuración para operaciones que modifican datos.
    Devuelve None si todo está bien, o una respuesta de error si no.
      - MODO_MANTENIMIENTO=true  -> 503
      - REQUIERE_API_KEY=true    -> exige cabecera X-API-KEY correcta (401)
    """
    if CONFIG["MODO_MANTENIMIENTO"]:
        return error(503, "Servidor en modo mantenimiento: escritura deshabilitada")
    if CONFIG["REQUIERE_API_KEY"]:
        if request.headers.get("X-API-KEY") != CONFIG["API_KEY"]:
            return error(401, "API key inválida o ausente (cabecera X-API-KEY)")
    return None


def validar_datos_producto(datos, parcial=False):
    """
    Valida y limpia el JSON recibido. Devuelve (datos_limpios, mensaje_error).
    parcial=True se usa en PUT: no todos los campos son obligatorios.
    """
    if not isinstance(datos, dict):
        return None, "El cuerpo debe ser un objeto JSON"
    limpio = {}
    try:
        if "nombre" in datos or not parcial:
            nombre = str(datos.get("nombre", "")).strip()
            if not nombre:
                return None, "El campo 'nombre' es obligatorio"
            limpio["nombre"] = nombre
        if "categoria" in datos:
            limpio["categoria"] = str(datos["categoria"]).strip() or "General"
        if "precio" in datos:
            limpio["precio"] = float(datos["precio"])
            if limpio["precio"] < 0:
                return None, "El precio no puede ser negativo"
        if "stock" in datos:
            limpio["stock"] = int(datos["stock"])
            if limpio["stock"] < 0:
                return None, "El stock no puede ser negativo"
    except (ValueError, TypeError):
        return None, "'precio' debe ser numérico y 'stock' un entero"
    return limpio, None


# ----------------------------------------------------------------------------
# INTERFAZ DE USUARIO (página web)
# ----------------------------------------------------------------------------
@action("index")
@action.uses("index.html")
def index():
    """Muestra la página principal. El HTML usa JavaScript para consumir la API."""
    return {"api_base": URL("api")}


# ----------------------------------------------------------------------------
# API REST - PRODUCTOS
# ----------------------------------------------------------------------------
@action("api/productos", method=["GET"])
@action.uses(db)
def listar_productos():
    """GET /api/productos  -> lista productos; admite ?q=texto y ?categoria=X."""
    consulta = db.producto.id > 0
    q = request.query.get("q")
    categoria = request.query.get("categoria")
    if q:
        consulta &= db.producto.nombre.contains(q)
    if categoria:
        consulta &= db.producto.categoria == categoria
    filas = db(consulta).select(orderby=db.producto.id)
    return {"ok": True, "total": len(filas), "productos": [producto_a_dict(f) for f in filas]}


@action("api/productos/<pid:int>", method=["GET"])
@action.uses(db)
def obtener_producto(pid):
    """GET /api/productos/<id>  -> devuelve un producto o 404."""
    fila = db.producto[pid]
    if not fila:
        return error(404, "Producto no encontrado")
    return {"ok": True, "producto": producto_a_dict(fila)}


@action("api/productos", method=["POST"])
@action.uses(db)
def crear_producto():
    """
    POST /api/productos  -> crea un producto.
    Aplica el parámetro MAX_PRODUCTOS: si ya se alcanzó, responde 409.
    """
    err = validar_escritura()
    if err:
        return err
    if db(db.producto).count() >= CONFIG["MAX_PRODUCTOS"]:
        return error(409, "Límite de productos alcanzado (MAX_PRODUCTOS=%s)" % CONFIG["MAX_PRODUCTOS"])
    datos, msg = validar_datos_producto(request.json)
    if msg:
        return error(400, msg)
    nuevo_id = db.producto.insert(**datos)
    response.status = 201
    return {"ok": True, "producto": producto_a_dict(db.producto[nuevo_id])}


@action("api/productos/<pid:int>", method=["PUT"])
@action.uses(db)
def modificar_producto(pid):
    """PUT /api/productos/<id>  -> modifica los campos enviados."""
    err = validar_escritura()
    if err:
        return err
    fila = db.producto[pid]
    if not fila:
        return error(404, "Producto no encontrado")
    datos, msg = validar_datos_producto(request.json, parcial=True)
    if msg:
        return error(400, msg)
    fila.update_record(**datos)
    return {"ok": True, "producto": producto_a_dict(db.producto[pid])}


@action("api/productos/<pid:int>", method=["DELETE"])
@action.uses(db)
def eliminar_producto(pid):
    """DELETE /api/productos/<id>  -> elimina el producto."""
    err = validar_escritura()
    if err:
        return err
    if not db.producto[pid]:
        return error(404, "Producto no encontrado")
    del db.producto[pid]
    return {"ok": True, "mensaje": "Producto %d eliminado" % pid}


@action("api/estadisticas", method=["GET"])
@action.uses(db)
def estadisticas():
    """GET /api/estadisticas -> totales del inventario (usa STOCK_MINIMO)."""
    filas = db(db.producto).select()
    return {
        "ok": True,
        "total_productos": len(filas),
        "unidades_totales": sum(f.stock for f in filas),
        "valor_inventario": round(sum(f.stock * f.precio for f in filas), 2),
        "productos_bajo_stock": sum(1 for f in filas if f.stock <= CONFIG["STOCK_MINIMO"]),
        "limite_productos": CONFIG["MAX_PRODUCTOS"],
    }


# ----------------------------------------------------------------------------
# API REST - CONFIGURACIÓN DEL SERVIDOR
# ----------------------------------------------------------------------------
@action("api/config", method=["GET"])
def ver_config():
    """GET /api/config -> parámetros actuales (la API_KEY nunca se muestra)."""
    visible = {k: v for k, v in CONFIG.items() if k != "API_KEY"}
    return {"ok": True, "config": visible}


@action("api/config", method=["PUT"])
def cambiar_config():
    """
    PUT /api/config -> cambia parámetros EN CALIENTE y los guarda en config.json.
    Solo se aceptan claves conocidas y del tipo correcto.
    (No usa validar_escritura() para poder salir del modo mantenimiento;
     sí exige API key si REQUIERE_API_KEY está activo.)
    """
    if CONFIG["REQUIERE_API_KEY"] and request.headers.get("X-API-KEY") != CONFIG["API_KEY"]:
        return error(401, "API key inválida o ausente (cabecera X-API-KEY)")
    datos = request.json
    if not isinstance(datos, dict):
        return error(400, "El cuerpo debe ser un objeto JSON")
    nuevos = {}
    for clave, valor in datos.items():
        if clave not in DEFAULTS:
            return error(400, "Parámetro desconocido: %s" % clave)
        tipo = type(DEFAULTS[clave])
        if tipo is int and (isinstance(valor, bool) or not isinstance(valor, int) or valor < 0):
            return error(400, "%s debe ser un entero >= 0" % clave)
        if tipo is bool and not isinstance(valor, bool):
            return error(400, "%s debe ser true o false" % clave)
        if tipo is str and not isinstance(valor, str):
            return error(400, "%s debe ser texto" % clave)
        nuevos[clave] = valor
    CONFIG.update(nuevos)      # efecto inmediato en todo el sistema
    guardar_config(CONFIG)     # persistencia en disco
    visible = {k: v for k, v in CONFIG.items() if k != "API_KEY"}
    return {"ok": True, "config": visible}
