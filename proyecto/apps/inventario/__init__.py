# -*- coding: utf-8 -*-
"""
Punto de entrada de la aplicación "inventario" para py4web.

py4web carga automáticamente cada carpeta dentro de /apps como una aplicación
y ejecuta su __init__.py. Aquí solo importamos los módulos que registran
las rutas (controllers) para que py4web las conozca.
"""
from . import controllers  # noqa: F401  (el import registra las rutas @action)
