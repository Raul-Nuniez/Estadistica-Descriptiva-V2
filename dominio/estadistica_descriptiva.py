import math
import statistics
from collections import Counter


def validar_valores(valores: list[float]) -> None:
    if not valores:
        raise ValueError("Se requiere al menos un valor numérico.")


def media(valores: list[float]) -> float:
    validar_valores(valores)
    return sum(valores) / len(valores)


def mediana(valores: list[float]) -> float:
    validar_valores(valores)
    return statistics.median(valores)


def moda(valores: list[float]) -> list[float]:
    validar_valores(valores)
    conteos = Counter(valores)
    maxima = max(conteos.values())
    return sorted([valor for valor, frecuencia in conteos.items() if frecuencia == maxima])


def rango(valores: list[float]) -> float:
    validar_valores(valores)
    return max(valores) - min(valores)


def varianza_poblacional(valores: list[float]) -> float:
    validar_valores(valores)
    promedio = media(valores)
    return sum((valor - promedio) ** 2 for valor in valores) / len(valores)


def desviacion_estandar_poblacional(valores: list[float]) -> float:
    return math.sqrt(varianza_poblacional(valores))


def desviacion_media(valores: list[float]) -> float:
    validar_valores(valores)
    promedio = media(valores)
    return sum(abs(valor - promedio) for valor in valores) / len(valores)


def media_geometrica(valores: list[float]) -> float | None:
    validar_valores(valores)
    if any(valor <= 0 for valor in valores):
        return None

    producto = 1.0
    for valor in valores:
        producto *= valor

    return producto ** (1 / len(valores))



