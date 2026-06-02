import csv

# CREAR LECTOR ROBUSTO
def detectar_separador(ruta: str, sample_lines: int = 10) -> str:
    """Detecta automáticamente si el CSV usa coma o punto y coma."""
    try:
        with open(ruta, newline="", encoding="utf-8") as f:
            lineas = [f.readline() for _ in range(sample_lines)]
            # Contar separadores en la primera línea no-vacía
            for linea in lineas:
                if linea.strip() and not linea.startswith("Excel") and not linea.startswith("Inventory"):
                    punto_coma_count = linea.count(";")
                    coma_count = linea.count(",")
                    print(f"Línea: {linea[:50]}")
                    print(f"  Puntos y comas: {punto_coma_count}, Comas: {coma_count}")
                    if punto_coma_count > coma_count:
                        return ";"
                    return ","
    except:
        pass
    return ","

sep = detectar_separador("tmp_universal.csv")
print(f"\n✓ Separador detectado: '{sep}'")

# Ahora leer saltando basura
print("\n=== LEYENDO CON SEPARADOR CORRECTO ===")
with open("tmp_universal.csv", newline="", encoding="utf-8") as f:
    # Saltar líneas basura
    for _ in range(4):
        f.readline()
    
    reader = csv.DictReader(f, delimiter=sep)
    print(f"Columnas: {reader.fieldnames}")
    
    # Leer primeras filas
    for i, row in enumerate(reader):
        if i >= 2:
            break
        print(f"Fila {i+1}: {row}")
