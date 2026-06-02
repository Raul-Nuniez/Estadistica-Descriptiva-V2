import argparse
import json

from aplicacion.servicio_analisis import ejecutar_analisis
from visualizacion.graficas import generar_todas_las_graficas


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sistema de estadística aplicada (versión simple)")
    parser.add_argument("--rooms-csv", required=True, help="Ruta al CSV de habitaciones (Rooms).")
    parser.add_argument("--bookings-csv", required=True, help="Ruta al CSV de reservas (Bookings).")
    parser.add_argument(
        "--variable",
        default="conteos_room_completed",
        choices=["conteos_room_completed", "duracion_noches", "precio", "num_huespedes"],
        help="Variable numérica a analizar.",
    )
    parser.add_argument("--salida-graficas", default="salida_graficas", help="Directorio de salida de gráficas.")
    parser.add_argument("--sin-graficas", action="store_true", help="No genera archivos de gráficas.")
    return parser


def main() -> None:
    parser = construir_parser()
    args = parser.parse_args()

    resultado = ejecutar_analisis(
        ruta_rooms_csv=args.rooms_csv,
        ruta_bookings_csv=args.bookings_csv,
        variable=args.variable,
    )

    print(json.dumps(resultado["estadistica_descriptiva"], indent=2, ensure_ascii=False))
    print(f"Datos analizados: {resultado['cantidad_datos']}")
    print(f"Número de clases (Sturges): {resultado['numero_clases']}")

    if not args.sin_graficas:
        rutas = generar_todas_las_graficas(
            tabla_frecuencias=resultado["tabla_frecuencias"],
            salida_dir=args.salida_graficas,
            titulo=resultado["titulo_distribucion"],
            etiqueta_intervalos=f"Intervalos de {resultado['etiqueta_variable']}",
        )
        print("Gráficas generadas:")
        for ruta in rutas:
            print(f"- {ruta}")


if __name__ == "__main__":
    main()
