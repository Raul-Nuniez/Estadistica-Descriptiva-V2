import random


def muestreo_aleatorio_simple(valores: list[float], tamano_muestra: int, semilla: int | None = 42) -> list[float]:
    if tamano_muestra <= 0:
        raise ValueError("El tamaño de muestra debe ser mayor que cero.")
    if tamano_muestra > len(valores):
        raise ValueError("El tamaño de muestra no puede ser mayor que la población.")
    randomizador = random.Random(semilla)
    return randomizador.sample(valores, tamano_muestra)
