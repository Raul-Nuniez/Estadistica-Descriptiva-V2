# Estadística aplicada 1

Sistema simple en Python para estadística descriptiva con arquitectura por capas en español.

## Estructura del proyecto

- `dominio/`: reglas estadísticas y agrupación por Sturges.
- `aplicacion/`: orquestación del caso de uso y extractores de variables.
- `infraestructura/`: lectura de CSV (Rooms y Bookings).
- `visualizacion/`: generación de gráficas (histograma y boxplot).
- `cli.py`: interfaz por línea de comandos.

## Requisitos

```bash
pip install -r requirements.txt
```

## Entradas esperadas

### Rooms.csv
Debe incluir columnas:
- `RoomID`
- `RoomType`
- `PricePerNight`

### Bookings.csv
Debe incluir columnas:
- `BookingID`
- `RoomID`
- `CheckInDate`
- `CheckOutDate`
- `NumGuests`
- `Status`

> Para los extractores de reservas se usa `Status=Completed`.

## Variables disponibles

- `conteos_room_completed`: conteo por `RoomID` de reservas completadas.
- `duracion_noches`: diferencia `CheckOutDate - CheckInDate` (noches) para reservas completadas.
- `precio`: precio por noche (`PricePerNight`) desde Rooms.
- `num_huespedes`: `NumGuests` de reservas completadas.

## Uso por CLI

```bash
python cli.py \
  --rooms-csv /ruta/Rooms.csv \
  --bookings-csv /ruta/Bookings.csv \
  --variable conteos_room_completed
```

Opciones disponibles:
- `--variable`: variable a analizar (default: `conteos_room_completed`)
- `--salida-graficas`: directorio destino (default: `salida_graficas`)
- `--sin-graficas`: solo cálculos, sin guardar imágenes

## Salidas

- Estadística descriptiva:
  - media, mediana, moda
  - varianza poblacional
  - desviación estándar poblacional
  - desviación media
  - rango
  - media geométrica (con validación, `None` si hay valores `<= 0`)
- Tabla de frecuencias por agrupación Sturges
- Gráficas:
  - histograma
  - boxplot

## Pruebas

```bash
pytest -q
```
