# -*- coding: utf-8 -*-
"""
Prueba rápida de la API (opcional). Con el servidor ya corriendo ejecutar:
    python apps/inventario/pruebas_automaticas.py
Solo usa la librería estándar de Python. Al final restaura la configuración.
"""
import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000/inventario/api"


def llamar(ruta, metodo="GET", cuerpo=None, cabeceras=None):
    """Hace una petición HTTP y devuelve (codigo_http, json)."""
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    h = {"Content-Type": "application/json"}
    h.update(cabeceras or {})
    req = urllib.request.Request(BASE + ruta, data=datos, method=metodo, headers=h)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def verificar(descripcion, obtenido, esperado):
    """Imprime OK/FALLO comparando el código HTTP obtenido con el esperado."""
    print(("[OK]    " if obtenido == esperado else "[FALLO] ") + descripcion,
          "(HTTP %s)" % obtenido)


codigo, r = llamar("/productos", "POST", {"nombre": "Prueba", "precio": 5, "stock": 1})
verificar("Crear producto", codigo, 201)
pid = r["producto"]["id"]
verificar("Producto con stock 1 queda 'bajo_stock'", r["producto"]["bajo_stock"], True)
verificar("Obtener producto", llamar("/productos/%d" % pid)[0], 200)
verificar("Modificar producto", llamar("/productos/%d" % pid, "PUT", {"stock": 50})[0], 200)
verificar("Datos inválidos -> 400", llamar("/productos", "POST", {"nombre": ""})[0], 400)
verificar("Producto inexistente -> 404", llamar("/productos/99999")[0], 404)

# --- Parámetros de configuración ---
llamar("/config", "PUT", {"STOCK_MINIMO": 100})
verificar("STOCK_MINIMO=100 => stock 50 es bajo",
          llamar("/productos/%d" % pid)[1]["producto"]["bajo_stock"], True)
llamar("/config", "PUT", {"STOCK_MINIMO": 5})

llamar("/config", "PUT", {"MODO_MANTENIMIENTO": True})
verificar("Mantenimiento => escritura 503", llamar("/productos", "POST", {"nombre": "x"})[0], 503)
llamar("/config", "PUT", {"MODO_MANTENIMIENTO": False})

llamar("/config", "PUT", {"REQUIERE_API_KEY": True})
verificar("Sin API key => 401", llamar("/productos/%d" % pid, "DELETE")[0], 401)
verificar("Con API key => 200",
          llamar("/productos/%d" % pid, "DELETE", cabeceras={"X-API-KEY": "clave-secreta-123"})[0], 200)
llamar("/config", "PUT", {"REQUIERE_API_KEY": False})
print("Configuración restaurada.")
