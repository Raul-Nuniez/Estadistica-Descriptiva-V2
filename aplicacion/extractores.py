from collections import defaultdict

from dominio.modelos import Habitacion, Reserva


def _filtrar_completadas(reservas: list[Reserva]) -> list[Reserva]:
    return [r for r in reservas if r.status.lower() == "completed"]


def extraer_conteos_por_room_id(habitaciones: list[Habitacion], reservas: list[Reserva]) -> list[float]:
    reservas_completadas = _filtrar_completadas(reservas)
    conteos = defaultdict(int)
    for reserva in reservas_completadas:
        conteos[reserva.room_id] += 1
    room_ids = [h.room_id for h in habitaciones]
    return [float(conteos[room_id]) for room_id in room_ids]


def extraer_duracion_noches(reservas: list[Reserva]) -> list[float]:
    reservas_completadas = _filtrar_completadas(reservas)
    return [float((r.check_out - r.check_in).days) for r in reservas_completadas]


def extraer_precio_por_noche(habitaciones: list[Habitacion]) -> list[float]:
    return [h.price_per_night for h in habitaciones]


def extraer_num_huespedes(reservas: list[Reserva]) -> list[float]:
    reservas_completadas = _filtrar_completadas(reservas)
    return [float(r.num_guests) for r in reservas_completadas]
