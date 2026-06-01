import math
from dominio.modelos import ClaseFrecuencia


def numero_clases_sturges(n: int) -> int:
    if n <= 0:
        raise ValueError("n debe ser mayor que cero.")
    return max(1, math.ceil(1 + 3.322 * math.log10(n)))


def construir_tabla_frecuencias(valores: list[float], clases: int) -> list[ClaseFrecuencia]:
    if not valores:
        raise ValueError("Se requiere al menos un dato para agrupar.")
    if clases <= 0:
        raise ValueError("El número de clases debe ser mayor que cero.")

    minimo = min(valores)
    maximo = max(valores)
    if minimo == maximo:
        ancho = 1.0
    else:
        ancho = (maximo - minimo) / clases

    limites = []
    actual = minimo
    for i in range(clases):
        inferior = actual
        superior = maximo if i == clases - 1 else minimo + (i + 1) * ancho
        limites.append((inferior, superior))
        actual = superior

    frecuencias = [0] * clases
    for valor in valores:
        if valor == maximo:
            indice = clases - 1
        else:
            indice = min(int((valor - minimo) / ancho), clases - 1)
        frecuencias[indice] += 1

    total = len(valores)
    acumulada = 0
    acumulada_rel = 0.0
    tabla: list[ClaseFrecuencia] = []
    for (inferior, superior), f_abs in zip(limites, frecuencias):
        acumulada += f_abs
        f_rel = f_abs / total
        acumulada_rel += f_rel
        tabla.append(
            ClaseFrecuencia(
                limite_inferior=inferior,
                limite_superior=superior,
                marca_clase=(inferior + superior) / 2,
                frecuencia_absoluta=f_abs,
                frecuencia_relativa=f_rel,
                frecuencia_acumulada=acumulada,
                frecuencia_relativa_acumulada=min(acumulada_rel, 1.0),
            )
        )
    return tabla
