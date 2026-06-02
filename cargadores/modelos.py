from dataclasses import dataclass


@dataclass(frozen=True)
class MetadataCSV:
    """Metadatos del CSV cargado."""
    ruta: str
    columnas_disponibles: list[str]
    filas_cargadas: int


@dataclass(frozen=True)
class ResultadoCarga:
    """Resultado de extracción de una columna."""
    valores: list[str]  # Valores RAW (strings)
    nombre_columna: str
    cantidad_filas: int
