# -*- coding: utf-8 -*-
"""
CONFIGURACIÓN DEL SERVIDOR
==========================
Estos parámetros modifican el comportamiento del sistema (requisito de la práctica).
Se guardan en el archivo `config.json`. Si el archivo no existe, se crea con los
valores por defecto de abajo. Se pueden cambiar de dos formas:

  1) Editando config.json a mano y reiniciando (o llamando a /api/config).
  2) En caliente, con  PUT /inventario/api/config  (o desde la interfaz web).

Parámetros:
  STOCK_MINIMO     (int)  : un producto con stock <= este valor se marca "BAJO STOCK".
  MAX_PRODUCTOS    (int)  : máximo de productos que acepta el servidor. Al superarlo,
                            POST /api/productos responde 409 (Conflicto).
  REQUIERE_API_KEY (bool) : si es true, las operaciones que MODIFICAN datos
                            (POST, PUT, DELETE) exigen la cabecera  X-API-KEY.
  API_KEY          (str)  : clave que se compara cuando REQUIERE_API_KEY es true.
  MODO_MANTENIMIENTO (bool): si es true, el servidor rechaza escrituras con 503.
"""
import json
import os

# Carpeta de esta aplicación y ruta del archivo de configuración
APP_DIR = os.path.dirname(__file__)
CONFIG_PATH = os.path.join(APP_DIR, "config.json")

# Valores por defecto (se usan si config.json no existe o le faltan claves)
DEFAULTS = {
    "STOCK_MINIMO": 5,
    "MAX_PRODUCTOS": 20,
    "REQUIERE_API_KEY": False,
    "API_KEY": "clave-secreta-123",
    "MODO_MANTENIMIENTO": False,
}


def cargar_config():
    """Lee config.json y lo mezcla con los valores por defecto."""
    config = dict(DEFAULTS)
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            config.update(json.load(f))
    else:
        guardar_config(config)  # primera ejecución: crea el archivo
    return config


def guardar_config(config):
    """Escribe la configuración en disco para que sobreviva a un reinicio."""
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


# Diccionario global y compartido: todos los módulos leen de aquí.
# Al modificarlo (con .update) el cambio se ve de inmediato en todo el sistema.
CONFIG = cargar_config()
