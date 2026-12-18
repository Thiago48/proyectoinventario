# -*- coding: utf-8 -*-
"""
Base de datos de la aplicación.

Usamos pyDAL (el ORM de py4web) con SQLite: no requiere instalar ningún
servidor de base de datos; se crea un archivo en la carpeta /databases.
"""
import os
from py4web import DAL, Field  # DAL de py4web: funciona como "fixture" (gestiona commit/rollback por petición)

DB_FOLDER = os.path.join(os.path.dirname(__file__), "databases")
os.makedirs(DB_FOLDER, exist_ok=True)

# Conexión. 'migrate=True' crea/actualiza la tabla automáticamente.
db = DAL("sqlite://storage.sqlite", folder=DB_FOLDER, pool_size=1, migrate=True)

# Tabla "producto": modelo de negocio = inventario de una tienda.
db.define_table(
    "producto",
    Field("nombre", "string", length=100, requires=None),
    Field("categoria", "string", length=50, default="General"),
    Field("precio", "double", default=0.0),
    Field("stock", "integer", default=0),
)
db.commit()
