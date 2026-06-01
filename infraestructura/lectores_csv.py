import csv
from datetime import date

from dominio.modelos import Habitacion, Reserva


def _parsear_fecha(valor: str) -> date:
    return date.fromisoformat(valor[:10])


def leer_habitaciones_csv(ruta_csv: str) -> list[Habitacion]:
    habitaciones: list[Habitacion] = []
    with open(ruta_csv, newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        columnas_requeridas = {"RoomID", "RoomType", "PricePerNight"}
        faltantes = columnas_requeridas - set(lector.fieldnames or [])
        if faltantes:
            raise ValueError(f"Faltan columnas en Rooms.csv: {sorted(faltantes)}")
        for fila in lector:
            room_id = fila.get("RoomID", "desconocido")
            price_raw = fila.get("PricePerNight", "")
            try:
                price = float(price_raw)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"PricePerNight inválido para RoomID={room_id}: {price_raw!r}"
                ) from exc
            habitaciones.append(
                Habitacion(
                    room_id=room_id,
                    room_type=fila["RoomType"],
                    price_per_night=price,
                )
            )
    return habitaciones


def leer_reservas_csv(ruta_csv: str) -> list[Reserva]:
    reservas: list[Reserva] = []
    with open(ruta_csv, newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        columnas_requeridas = {"BookingID", "RoomID", "CheckInDate", "CheckOutDate", "NumGuests", "Status"}
        faltantes = columnas_requeridas - set(lector.fieldnames or [])
        if faltantes:
            raise ValueError(f"Faltan columnas en Bookings.csv: {sorted(faltantes)}")
        for fila in lector:
            booking_id = fila.get("BookingID", "desconocido")
            num_guests_raw = fila.get("NumGuests", "")
            try:
                num_guests = int(num_guests_raw)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"NumGuests inválido para BookingID={booking_id}: {num_guests_raw!r}"
                ) from exc
            reservas.append(
                Reserva(
                    booking_id=booking_id,
                    room_id=fila["RoomID"],
                    check_in=_parsear_fecha(fila["CheckInDate"]),
                    check_out=_parsear_fecha(fila["CheckOutDate"]),
                    num_guests=num_guests,
                    status=fila["Status"],
                )
            )
    return reservas
