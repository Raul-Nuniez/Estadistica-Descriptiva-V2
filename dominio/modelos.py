from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Habitacion:
    """Representa una habitación/propuesta de precio."""
    room_id: str
    room_type: str
    price_per_night: float


@dataclass(frozen=True)
class Reserva:
    """Representa una reserva/booking."""
    booking_id: str
    room_id: str
    check_in: date
    check_out: date
    num_guests: int
    status: str


@dataclass(frozen=True)
class ResultadoLimpieza:
    """Resultado de limpieza y validación de valores."""
    valores_limpios: list[float]
    cantidad_original: int
    cantidad_final: int
    motivos_rechazo: dict[str, int]  # {"nulo": 3, "no_numérico": 2, ...}
    auditoría: str  # Mensaje legible para UI


@dataclass(frozen=True)
class ClaseFrecuencia:
    """Fila de tabla de frecuencias agrupadas."""
    limite_inferior: float
    limite_superior: float
    marca_clase: float
    frecuencia_absoluta: int
    frecuencia_relativa: float
    frecuencia_acumulada: int
    frecuencia_relativa_acumulada: float


@dataclass(frozen=True)
class CategoriaFrecuencia:
    """Fila de tabla de frecuencias para variables categóricas."""
    categoria: str
    frecuencia_absoluta: int
    frecuencia_relativa: float
    frecuencia_porcentual: float
    frecuencia_acumulada: int
    frecuencia_relativa_acumulada: float
