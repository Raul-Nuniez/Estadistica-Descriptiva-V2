import csv
from cargadores.lector_universal import cargar_csv, extraer_columna
from cargadores.detector_columnas import detectar_tipo_columna
import os

# Verificar si existe tmp_universal.csv
if os.path.exists("tmp_universal.csv"):
    print("=== ANALIZANDO tmp_universal.csv ===\n")
    
    try:
        metadata = cargar_csv("tmp_universal.csv")
        print(f"✓ CSV cargado: {metadata.filas_cargadas} filas")
        print(f"✓ Columnas: {metadata.columnas_disponibles}\n")
        
        for col in metadata.columnas_disponibles[:5]:
            print(f"--- Columna: {col} ---")
            resultado = extraer_columna("tmp_universal.csv", col)
            
            # Mostrar primeros valores
            print(f"  Primeros 3 valores RAW: {resultado.valores[:3]}")
            print(f"  Tipo de datos: {type(resultado.valores[0])}")
            
            # Detectar tipo
            tipo = detectar_tipo_columna(resultado.valores)
            print(f"  Tipo detectado: {tipo}\n")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
else:
    print("❌ tmp_universal.csv NO EXISTE")
    print("Archivos en carpeta:")
    for f in os.listdir("."):
        if f.endswith(".csv"):
            print(f"  - {f}")
