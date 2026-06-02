from dataclasses import asdict

from aplicacion.extractores import (
    extraer_conteos_por_room_id,
    extraer_duracion_noches,
    extraer_num_huespedes,
    extraer_precio_por_noche,
)
from dominio.agrupacion import construir_tabla_frecuencias, numero_clases_sturges
from dominio.estadistica_descriptiva import (
    desviacion_estandar_poblacional,
    desviacion_media,
    media,
    media_geometrica,
    mediana,
    moda,
    rango,
    varianza_poblacional,
)
from dominio.estadistica_categorica import (
    construir_tabla_categorica,
    moda_categorica,
    categorias_marginales,
    indice_concentracion,
)
from filtrado.limpiador import limpiar_valores, limpiar_valores_categoricos
from cargadores.detector_columnas import detectar_tipo_columna
from cargadores.lector_universal import extraer_columna
from infraestructura.lectores_csv import leer_habitaciones_csv, leer_reservas_csv


def obtener_etiqueta_variable(variable: str) -> str:
    if variable == "conteos_room_completed":
        return "conteos por habitación"
    if variable == "duracion_noches":
        return "noches"
    if variable == "precio":
        return "precios"
    if variable == "num_huespedes":
        return "huéspedes"
    raise ValueError(
        "Variable no soportada. Usa: conteos_room_completed, duracion_noches, precio, num_huespedes."
    )


def obtener_titulo_distribucion(variable: str) -> str:
    return f"Distribución de {obtener_etiqueta_variable(variable)}"

def _obtener_valores(
    variable: str,
    ruta_rooms_csv: str,
    ruta_bookings_csv: str,
) -> list[float]:
    habitaciones = leer_habitaciones_csv(ruta_rooms_csv)
    reservas = leer_reservas_csv(ruta_bookings_csv)
    if variable == "conteos_room_completed":
        return extraer_conteos_por_room_id(habitaciones, reservas)
    if variable == "duracion_noches":
        return extraer_duracion_noches(reservas)
    if variable == "precio":
        return extraer_precio_por_noche(habitaciones)
    if variable == "num_huespedes":
        return extraer_num_huespedes(reservas)
    raise ValueError(
        "Variable no soportada. Usa: conteos_room_completed, duracion_noches, precio, num_huespedes."
    )


def _construir_resultado_estadistico(valores: list[float], etiqueta_variable: str, variable: str) -> dict:
    if not valores:
        raise ValueError("No se obtuvieron datos para analizar.")

    n = len(valores)
    clases = numero_clases_sturges(n)
    tabla = construir_tabla_frecuencias(valores, clases)

    return {
        "variable": variable,
        "etiqueta_variable": etiqueta_variable,
        "titulo_distribucion": f"Distribución de {etiqueta_variable}",
        "cantidad_datos": n,
        "numero_clases": clases,
        "tabla_frecuencias": [asdict(clase) for clase in tabla],
        "estadistica_descriptiva": {
            "media": media(valores),
            "mediana": mediana(valores),
            "moda": moda(valores),
            "varianza_poblacional": varianza_poblacional(valores),
            "desviacion_estandar_poblacional": desviacion_estandar_poblacional(valores),
            "desviacion_media": desviacion_media(valores),
            "rango": rango(valores),
            "media_geometrica": media_geometrica(valores),
        },
        "poblacion": valores,
    }


def ejecutar_analisis(
    ruta_rooms_csv: str,
    ruta_bookings_csv: str,
    variable: str,
) -> dict:
    valores = _obtener_valores(variable, ruta_rooms_csv, ruta_bookings_csv)
    return _construir_resultado_estadistico(valores, obtener_etiqueta_variable(variable), variable)


def _construir_resultado_categorico(valores: list[str], nombre_columna: str) -> dict:
    """Construye el resultado estadístico para una variable categórica."""
    if not valores:
        raise ValueError("No se obtuvieron datos categóricos para analizar.")

    tabla = construir_tabla_categorica(valores)

    return {
        "tipo_variable": "categórica",
        "variable": nombre_columna,
        "etiqueta_variable": nombre_columna,
        "cantidad_datos": len(valores),
        "categorias_unicas": len(tabla),
        "tabla_frecuencias": [asdict(cat) for cat in tabla],
        "estadistica_descriptiva": {
            "moda": moda_categorica(valores),
            "indice_concentracion": indice_concentracion(tabla),
            "categorias_marginales": categorias_marginales(tabla),
        },
    }


def ejecutar_analisis_universal(
    ruta_csv: str,
    nombre_columna: str,
    forzar_tipo: str | None = None,
) -> dict:
    """
    Analiza una columna de cualquier CSV detectando automáticamente si es
    numérica o categórica y aplicando el pipeline correspondiente.
    """
    resultado_extraccion = extraer_columna(ruta_csv, nombre_columna)
    # Permitir que el llamador forzar el tipo ("numérica" o "categórica").
    tipo = forzar_tipo if forzar_tipo in ("numérica", "categórica") else detectar_tipo_columna(resultado_extraccion.valores)

    if tipo == "numérica":
        limpieza = limpiar_valores(resultado_extraccion.valores)

        if not limpieza.valores_limpios:
            raise ValueError(f"No se obtuvieron valores numéricos válidos para '{nombre_columna}'.")

        resultado = _construir_resultado_estadistico(limpieza.valores_limpios, nombre_columna, nombre_columna)
        resultado["tipo_variable"] = "numérica"
        resultado["auditoria_limpieza"] = {
            "original": limpieza.cantidad_original,
            "validos": limpieza.cantidad_final,
            "tasa_retencion": (limpieza.cantidad_final / limpieza.cantidad_original * 100) if limpieza.cantidad_original > 0 else 0,
            "motivos_rechazo": limpieza.motivos_rechazo,
            "auditoria": limpieza.auditoría,
        }
        return resultado

    else:  # categórica
        limpieza = limpiar_valores_categoricos(resultado_extraccion.valores)

        if not limpieza.valores_limpios:
            raise ValueError(f"No se obtuvieron valores válidos para '{nombre_columna}'.")

        resultado = _construir_resultado_categorico(limpieza.valores_limpios, nombre_columna)
        resultado["auditoria_limpieza"] = {
            "original": limpieza.cantidad_original,
            "validos": limpieza.cantidad_final,
            "tasa_retencion": (limpieza.cantidad_final / limpieza.cantidad_original * 100) if limpieza.cantidad_original > 0 else 0,
            "nulos_descartados": limpieza.nulos_descartados,
            "auditoria": limpieza.auditoría,
        }
        return resultado
