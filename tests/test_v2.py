from cargadores.lector_universal import cargar_csv, extraer_columna
from cargadores.detector_columnas import detectar_tipo_columna

print("=== TEST NUEVO LECTOR ===\n")

metadata = cargar_csv("tmp_universal.csv")
print(f"✓ CSV cargado: {metadata.filas_cargadas} filas")
print(f"✓ Columnas: {metadata.columnas_disponibles}\n")

for col in metadata.columnas_disponibles[:4]:
    print(f"--- {col} ---")
    resultado = extraer_columna("tmp_universal.csv", col)
    print(f"  Primeros 3: {resultado.valores[:3]}")
    
    tipo = detectar_tipo_columna(resultado.valores)
    print(f"  Tipo: {tipo}\n")
