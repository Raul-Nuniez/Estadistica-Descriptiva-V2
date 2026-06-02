from filtrado.modelos import ResultadoLimpieza


def limpiar_valores(valores_raw: list[str]) -> ResultadoLimpieza:
    """
    Limpia y valida valores, rechazando inválidos con auditoría detallada.
    
    Motivos de rechazo:
    - "nulo": valor vacío o solo espacios
    - "no_numérico": no se puede convertir a float
    
    Args:
        valores_raw: Lista de valores como strings
        
    Returns:
        ResultadoLimpieza con valores limpios y auditoría
    """
    valores_limpios = []
    motivos = {"nulo": 0, "no_numérico": 0}
    
    for valor in valores_raw:
        # Detectar nulo
        if not valor or valor.strip() == "":
            motivos["nulo"] += 1
            continue
        
        # Intentar conversión a float
        try:
            valor_limpio = float(valor.strip())
            valores_limpios.append(valor_limpio)
        except ValueError:
            motivos["no_numérico"] += 1
    
    cantidad_original = len(valores_raw)
    cantidad_final = len(valores_limpios)
    porcentaje_retención = (cantidad_final / cantidad_original * 100) if cantidad_original > 0 else 0
    
    motivos_no_cero = {k: v for k, v in motivos.items() if v > 0}
    
    auditoría = (
        f"Registros originales: {cantidad_original} | "
        f"Registros válidos: {cantidad_final} | "
        f"Tasa de retención: {porcentaje_retención:.1f}% | "
        f"Rechazados: {motivos_no_cero if motivos_no_cero else 'ninguno'}"
    )
    
    return ResultadoLimpieza(
        valores_limpios=valores_limpios,
        cantidad_original=cantidad_original,
        cantidad_final=cantidad_final,
        motivos_rechazo=motivos,
        auditoría=auditoría,
    )


def validar_rango(
    valores: list[float],
    min_val: float = None,
    max_val: float = None,
) -> tuple[list[float], str]:
    """
    Valida que los valores estén dentro de un rango opcional.
    
    Args:
        valores: Lista de floats validados
        min_val: Mínimo permitido (None = sin límite inferior)
        max_val: Máximo permitido (None = sin límite superior)
        
    Returns:
        Tupla (valores_filtrados, auditoría)
    """
    if min_val is None and max_val is None:
        return valores, "Sin validación de rango"
    
    rechazados = 0
    valores_filtrados = []
    
    for v in valores:
        if min_val is not None and v < min_val:
            rechazados += 1
            continue
        if max_val is not None and v > max_val:
            rechazados += 1
            continue
        valores_filtrados.append(v)
    
    auditoría = f"Rango: [{min_val}, {max_val}] | Rechazados por rango: {rechazados}"
    return valores_filtrados, auditoría


def limpiar_valores_categoricos(valores_raw: list[str]) -> "ResultadoLimpiezaCategorica":
    """
    Limpia valores categóricos: solo descarta nulos y vacíos.
    No convierte ni rechaza texto — cualquier string no vacío es válido.

    Args:
        valores_raw: Lista de valores como strings

    Returns:
        ResultadoLimpiezaCategorica con valores limpios y auditoría
    """
    from filtrado.modelos import ResultadoLimpiezaCategorica

    valores_limpios = []
    nulos = 0

    for valor in valores_raw:
        if not valor or valor.strip() == "":
            nulos += 1
        else:
            valores_limpios.append(valor.strip())

    cantidad_original = len(valores_raw)
    cantidad_final = len(valores_limpios)
    tasa = (cantidad_final / cantidad_original * 100) if cantidad_original > 0 else 0

    auditoría = (
        f"Registros originales: {cantidad_original} | "
        f"Registros válidos: {cantidad_final} | "
        f"Tasa de retención: {tasa:.1f}% | "
        f"Nulos descartados: {nulos}"
    )

    return ResultadoLimpiezaCategorica(
        valores_limpios=valores_limpios,
        cantidad_original=cantidad_original,
        cantidad_final=cantidad_final,
        nulos_descartados=nulos,
        auditoría=auditoría,
    )
