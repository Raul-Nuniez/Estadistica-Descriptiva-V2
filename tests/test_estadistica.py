from dominio.agrupacion import construir_tabla_frecuencias, numero_clases_sturges
from dominio.estadistica_descriptiva import (
    media,
    media_geometrica,
    mediana,
    moda,
    rango,
    varianza_poblacional,
)


def test_medidas_basicas():
    datos = [1, 2, 2, 4]
    assert media(datos) == 2.25
    assert mediana(datos) == 2
    assert moda(datos) == [2]
    assert varianza_poblacional(datos) == 1.1875
    assert rango(datos) == 3


def test_media_geometrica_validada():
    assert media_geometrica([1, 4, 16]) == 4.0
    assert media_geometrica([1, 0, 2]) is None


def test_agrupacion_sturges():
    datos = [1, 2, 3, 4, 5, 6, 7, 8]
    clases = numero_clases_sturges(len(datos))
    assert clases >= 1
    tabla = construir_tabla_frecuencias(datos, clases)
    assert sum(c.frecuencia_absoluta for c in tabla) == len(datos)
