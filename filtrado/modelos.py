"""Compat shim: reexportar modelos desde `filtrado.filtrado_modelos`.

Esto permite mantener importaciones como `from filtrado.modelos import ResultadoLimpieza`
sin cambiar múltiples archivos.
"""
from .filtrado_modelos import (
    ResultadoLimpieza,
    ResultadoLimpiezaCategorica,
)

__all__ = [
    "ResultadoLimpieza",
    "ResultadoLimpiezaCategorica",
]
