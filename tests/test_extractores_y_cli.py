from pathlib import Path

from aplicacion.extractores import (
    extraer_conteos_por_room_id,
    extraer_duracion_noches,
    extraer_num_huespedes,
    extraer_precio_por_noche,
)
from aplicacion.servicio_analisis import ejecutar_analisis
from infraestructura.lectores_csv import leer_habitaciones_csv, leer_reservas_csv


def _crear_csvs(tmp_path: Path) -> tuple[Path, Path]:
    rooms = tmp_path / "Rooms.csv"
    bookings = tmp_path / "Bookings.csv"
    rooms.write_text(
        "RoomID,RoomType,PricePerNight\n"
        "R1,Standard,100\n"
        "R2,Suite,200\n",
        encoding="utf-8",
    )
    bookings.write_text(
        "BookingID,RoomID,CheckInDate,CheckOutDate,NumGuests,Status\n"
        "B1,R1,2026-01-01,2026-01-03,2,Completed\n"
        "B2,R1,2026-01-10,2026-01-11,1,Cancelled\n"
        "B3,R2,2026-01-05,2026-01-07,3,Completed\n",
        encoding="utf-8",
    )
    return rooms, bookings


def test_extractores_basicos(tmp_path: Path):
    rooms, bookings = _crear_csvs(tmp_path)
    habitaciones = leer_habitaciones_csv(str(rooms))
    reservas = leer_reservas_csv(str(bookings))

    assert extraer_precio_por_noche(habitaciones) == [100.0, 200.0]
    assert extraer_conteos_por_room_id(habitaciones, reservas) == [1.0, 1.0]
    assert extraer_duracion_noches(reservas) == [2.0, 2.0]
    assert extraer_num_huespedes(reservas) == [2.0, 3.0]


def test_ejecucion_analisis_integrado(tmp_path: Path):
    rooms, bookings = _crear_csvs(tmp_path)
    resultado = ejecutar_analisis(
        ruta_rooms_csv=str(rooms),
        ruta_bookings_csv=str(bookings),
        variable="conteos_room_completed",
    )
    assert resultado["cantidad_datos"] == 2
    assert "media" in resultado["estadistica_descriptiva"]
    assert len(resultado["tabla_frecuencias"]) >= 1
