from dataclasses import dataclass


@dataclass(frozen=True)
class ResultadoLimpieza:
    """Resultado de limpieza y validación de valores."""
    valores_limpios: list[float]
    cantidad_original: int
    cantidad_final: int
    motivos_rechazo: dict[str, int]  # {"nulo": 3, "no_numérico": 2, ...}
    auditoría: str  # Mensaje legible para UI


@dataclass(frozen=True)
class ResultadoLimpiezaCategorica:
    """Resultado de limpieza de valores categóricos."""
    valores_limpios: list[str]
    cantidad_original: int
    cantidad_final: int
    nulos_descartados: int
    auditoría: str
