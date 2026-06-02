from cargadores.modelos import ResultadoCarga


def detectar_tipo_columna(valores_raw: list[str], threshold: float = 0.70) -> str:
    """
    Detecta si una columna es numérica o categórica.
    
    Usa threshold: si ≥70% de valores NO-NULOS pueden convertirse a float, es numérica.
    
    Args:
        valores_raw: Lista de valores como strings
        threshold: Porcentaje mínimo de conversiones exitosas (default: 0.70)
        
    Returns:
        "numérica" o "categórica"
    """
    if not valores_raw:
        return "categórica"
    
    # Filtrar nulos primero
    valores_no_nulos = [v.strip() for v in valores_raw if v and v.strip()]
    
    if not valores_no_nulos:
        return "categórica"
    
    # Contar conversiones exitosas SOLO sobre no-nulos
    exitosas = 0
    for valor in valores_no_nulos:
        try:
            float(valor)
            exitosas += 1
        except ValueError:
            pass
    
    tasa = exitosas / len(valores_no_nulos)
    return "numérica" if tasa >= threshold else "categórica"
