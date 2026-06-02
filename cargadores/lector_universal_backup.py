import csv
from cargadores.modelos import MetadataCSV, ResultadoCarga


def cargar_csv(ruta: str) -> MetadataCSV:
    """
    Carga cualquier CSV y devuelve metadata (columnas disponibles, cantidad de filas).
    
    Args:
        ruta: Ruta al archivo CSV
        
    Returns:
        MetadataCSV con columnas disponibles y cantidad de filas
        
    Raises:
        FileNotFoundError: Si el archivo no existe
        ValueError: Si el CSV está vacío o es inválido
    """
    try:
        with open(ruta, newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            if not lector.fieldnames:
                raise ValueError(f"CSV vacío o sin encabezados: {ruta}")
            
            filas = list(lector)
            if not filas:
                raise ValueError(f"CSV sin datos: {ruta}")
            
            return MetadataCSV(
                ruta=ruta,
                columnas_disponibles=list(lector.fieldnames),
                filas_cargadas=len(filas),
            )
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Archivo no encontrado: {ruta}") from e
    except Exception as e:
        raise ValueError(f"Error al leer CSV {ruta}: {e}") from e


def extraer_columna(ruta: str, nombre_columna: str) -> ResultadoCarga:
    """
    Extrae los valores RAW (sin procesar) de una columna específica.
    Limpia espacios en blanco automáticamente.
    
    Args:
        ruta: Ruta al CSV
        nombre_columna: Nombre exacto de la columna a extraer
        
    Returns:
        ResultadoCarga con valores RAW y cantidad de filas
        
    Raises:
        ValueError: Si la columna no existe o está vacía
    """
    try:
        with open(ruta, newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            if not lector.fieldnames:
                raise ValueError(f"CSV sin encabezados: {ruta}")

            if nombre_columna not in lector.fieldnames:
                columnas_disponibles = ", ".join(lector.fieldnames)
                raise ValueError(
                    f"Columna '{nombre_columna}' no encontrada. "
                    f"Disponibles: {columnas_disponibles}"
                )

            valores = []
            for fila in lector:
                valor = fila.get(nombre_columna, "").strip()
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
