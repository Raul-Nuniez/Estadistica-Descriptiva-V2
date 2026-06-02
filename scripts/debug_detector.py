# TEST DETECTOR
print("=== TEST DIRECTO ===")
from cargadores.detector_columnas import detectar_tipo_columna

test_casos = [
    (["1", "2", "3", "4", "5"], "números puros"),
    ([" 1 ", " 2 ", " 3 "], "números con espacios"),
    (["1.5", "2.3", "3.7"], "decimales"),
    (["nombre", "ciudad", "país"], "texto puro"),
]

for valores, desc in test_casos:
    resultado = detectar_tipo_columna(valores)
    print(f"{desc:25} -> {resultado}")
