from collections import Counter
from dominio.modelos import CategoriaFrecuencia


def moda_categorica(valores: list[str]) -> list[str]:
    """
    Retorna la(s) categoría(s) más frecuente(s).
    Puede haber más de una si hay empate.
    """
    if not valores:
        raise ValueError("Se requiere al menos un valor categórico.")
    conteos = Counter(valores)
    maxima = max(conteos.values())
    return sorted([cat for cat, freq in conteos.items() if freq == maxima])


def categorias_marginales(tabla: list[CategoriaFrecuencia], umbral: float = 0.05) -> list[str]:
    """
    Retorna categorías con frecuencia relativa menor al umbral (default 5%).
    Estas son categorías con baja representación en el dataset.
    """
    return [fila.categoria for fila in tabla if fila.frecuencia_relativa < umbral]


def indice_concentracion(tabla: list[CategoriaFrecuencia]) -> float:
    """
    Índice de concentración: frecuencia relativa de la categoría más frecuente.
    - Valor cercano a 1.0 → datos muy concentrados en una categoría.
    - Valor cercano a 1/n → distribución uniforme.
    """
    if not tabla:
        return 0.0
    return max(fila.frecuencia_relativa for fila in tabla)


def construir_tabla_categorica(valores: list[str]) -> list[CategoriaFrecuencia]:
    """
    Construye la tabla de frecuencias para una variable categórica.
    Ordenada de mayor a menor frecuencia absoluta.

    Args:
        valores: Lista de strings ya limpios (sin nulos)

    Returns:
        Lista de CategoriaFrecuencia con absolutas, relativas, porcentuales y acumuladas.
    """
    if not valores:
        raise ValueError("Se requiere al menos un valor categórico.")

    total = len(valores)
    conteos = Counter(valores)

    # Ordenar por frecuencia descendente, luego alfabéticamente para desempates
    categorias_ordenadas = sorted(conteos.items(), key=lambda x: (-x[1], x[0]))

    tabla: list[CategoriaFrecuencia] = []
    acumulada_abs = 0
    acumulada_rel = 0.0

    for categoria, freq_abs in categorias_ordenadas:
        acumulada_abs += freq_abs
        freq_rel = freq_abs / total
        acumulada_rel += freq_rel

        tabla.append(CategoriaFrecuencia(
            categoria=categoria,
            frecuencia_absoluta=freq_abs,
            frecuencia_relativa=round(freq_rel, 4),
            frecuencia_porcentual=round(freq_rel * 100, 2),
            frecuencia_acumulada=acumulada_abs,
            frecuencia_relativa_acumulada=round(min(acumulada_rel, 1.0), 4),
        ))

    return tabla
