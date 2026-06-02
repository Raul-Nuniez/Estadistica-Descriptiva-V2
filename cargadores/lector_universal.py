import csv
from cargadores.modelos import MetadataCSV, ResultadoCarga


def detectar_separador(ruta: str, sample_lines: int = 20) -> str:
    """
    Detecta automáticamente si el CSV usa coma, punto y coma, o tabulación.
    
    Args:
        ruta: Ruta al archivo CSV
        sample_lines: Número de líneas a inspeccionar
        
    Returns:
        El separador detectado: ',', ';', o '\t'
    """
    try:
        with open(ruta, newline="", encoding="utf-8") as f:
            lineas = [f.readline() for _ in range(sample_lines)]
            
            # Buscar primera línea que NO sea basura
            for linea in lineas:
                linea_limpia = linea.strip()
                if not linea_limpia or linea_limpia.startswith("Excel") or linea_limpia.startswith("Inventory"):
                    continue
                
                # Contar separadores posibles
                comas = linea.count(",")
                punto_comas = linea.count(";")
                tabs = linea.count("\t")
                
                # Retornar el más frecuente
                separadores = {"," : comas, ";" : punto_comas, "\t": tabs}
                if max(separadores.values()) > 0:
                    return max(separadores, key=separadores.get)
    except:
        pass
    
    return ","  # Default


def limpiar_headers(fieldnames: list[str]) -> list[str]:
    """Limpia headers de saltos de línea y espacios extras."""
    return [name.replace("\n", " ").replace("\r", " ").strip() for name in fieldnames]


def saltar_lineas_basura(ruta: str) -> int:
    """
    Detecta cuántas líneas basura hay al inicio del CSV.
    Retorna el número de líneas a saltar.
    """
    try:
        with open(ruta, newline="", encoding="utf-8") as f:
            for i, linea in enumerate(f):
                linea_limpia = linea.strip()
                # Línea basura si está vacía o tiene solo separadores
                if not linea_limpia:
                    continue
                if all(c in ";\n\r\t " for c in linea_limpia):
                    continue
                if linea_limpia.startswith("Excel"):
                    continue
                if linea_limpia.startswith("Inventory"):
                    continue
                # Primera línea "real" encontrada
                return i
    except:
        pass
    return 0


def cargar_csv(ruta: str) -> MetadataCSV:
    """
    Carga cualquier CSV detectando automáticamente separador y limpiando basura.
    
    Args:
        ruta: Ruta al archivo CSV
        
    Returns:
        MetadataCSV con columnas disponibles y cantidad de filas
        
    Raises:
        FileNotFoundError: Si el archivo no existe
        ValueError: Si el CSV está vacío o es inválido
    """
    try:
        # Detectar separador
        separador = detectar_separador(ruta)
        
        # Saltar líneas basura
        lineas_a_saltar = saltar_lineas_basura(ruta)
        
        with open(ruta, newline="", encoding="utf-8") as archivo:
            # Saltar líneas basura
            for _ in range(lineas_a_saltar):
                archivo.readline()
            
            # Leer CSV
            lector = csv.DictReader(archivo, delimiter=separador)
            
            if not lector.fieldnames:
                raise ValueError(f"CSV vacío o sin encabezados: {ruta}")
            
            # Limpiar headers
            fieldnames_limpios = limpiar_headers(list(lector.fieldnames))
            
            filas = list(lector)
            if not filas:
                raise ValueError(f"CSV sin datos: {ruta}")
            
            return MetadataCSV(
                ruta=ruta,
                columnas_disponibles=fieldnames_limpios,
                filas_cargadas=len(filas),
            )
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Archivo no encontrado: {ruta}") from e
    except Exception as e:
        raise ValueError(f"Error al leer CSV {ruta}: {e}") from e


def extraer_columna(ruta: str, nombre_columna: str) -> ResultadoCarga:
    """
    Extrae los valores RAW de una columna específica.
    Detecta automáticamente separador y limpia headers.
    
    Args:
        ruta: Ruta al CSV
        nombre_columna: Nombre exacto de la columna a extraer
        
    Returns:
        ResultadoCarga con valores RAW limpios
        
    Raises:
        ValueError: Si la columna no existe o está vacía
    """
    try:
        # Detectar separador
        separador = detectar_separador(ruta)
        
        # Saltar líneas basura
        lineas_a_saltar = saltar_lineas_basura(ruta)
        
        with open(ruta, newline="", encoding="utf-8") as archivo:
            # Saltar líneas basura
            for _ in range(lineas_a_saltar):
                archivo.readline()
            
            # Leer CSV
            lector = csv.DictReader(archivo, delimiter=separador)
            
            if not lector.fieldnames:
                raise ValueError(f"CSV sin encabezados: {ruta}")
            
            # Limpiar headers
            fieldnames_limpios = limpiar_headers(list(lector.fieldnames))
            
            # Buscar columna (permitiendo match parcial después de limpiar)
            nombre_columna_limpio = nombre_columna.replace("\n", " ").strip()
            col_encontrada = None
            col_original = None
            
            for col_clean, col_orig in zip(fieldnames_limpios, lector.fieldnames):
                if col_clean == nombre_columna_limpio or col_orig == nombre_columna:
                    col_encontrada = col_orig
                    break
            
            if not col_encontrada:
                columnas_disponibles = ", ".join(fieldnames_limpios)
                raise ValueError(
                    f"Columna '{nombre_columna}' no encontrada. "
                    f"Disponibles: {columnas_disponibles}"
                )
            
            # Extraer valores
            valores = []
            for fila in lector:
                valor = fila.get(col_encontrada, "").strip()
                valores.append(valor)
            
            if not valores:
                raise ValueError(f"Columna '{nombre_columna}' sin datos")
            
            return ResultadoCarga(
                valores=valores,
                nombre_columna=nombre_columna,
                cantidad_filas=len(valores),
            )
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Archivo no encontrado: {ruta}") from e
    except Exception as e:
        raise ValueError(f"Error al extraer columna '{nombre_columna}': {e}") from e
