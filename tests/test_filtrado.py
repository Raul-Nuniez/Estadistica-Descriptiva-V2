import pytest
from filtrado.limpiador import limpiar_valores, validar_rango


class TestLimpiador:
    """Tests para filtrado.limpiador"""
    
    def test_limpiar_valores_exitosos(self):
        """Limpiar valores numéricos válidos."""
        valores_raw = ["1.5", "2.0", "3.5"]
        resultado = limpiar_valores(valores_raw)
        assert resultado.valores_limpios == [1.5, 2.0, 3.5]
        assert resultado.cantidad_original == 3
        assert resultado.cantidad_final == 3
        assert resultado.motivos_rechazo == {"nulo": 0, "no_numérico": 0}
    
    def test_limpiar_valores_con_nulos(self):
        """Limpiar valores con nulos → rechaza nulos."""
        valores_raw = ["1.5", "", "2.0", None, "3.5"]
        resultado = limpiar_valores(valores_raw)
        assert resultado.valores_limpios == [1.5, 2.0, 3.5]
        assert resultado.cantidad_original == 5
        assert resultado.cantidad_final == 3
        assert resultado.motivos_rechazo["nulo"] == 2
    
    def test_limpiar_valores_con_invalidos(self):
        """Limpiar valores con texto inválido → rechaza no-numéricos."""
        valores_raw = ["1.5", "Alice", "2.0", "Bob", "3.5"]
        resultado = limpiar_valores(valores_raw)
        assert resultado.valores_limpios == [1.5, 2.0, 3.5]
        assert resultado.cantidad_original == 5
        assert resultado.cantidad_final == 3
        assert resultado.motivos_rechazo["no_numérico"] == 2
    
    def test_limpiar_valores_con_espacios(self):
        """Limpiar valores con espacios en blanco → rechaza vacíos."""
        valores_raw = ["1.5", "   ", "2.0", "\t", "3.5"]
        resultado = limpiar_valores(valores_raw)
        assert resultado.valores_limpios == [1.5, 2.0, 3.5]
        assert resultado.cantidad_original == 5
        assert resultado.cantidad_final == 3
        assert resultado.motivos_rechazo["nulo"] == 2
    
    def test_limpiar_valores_tasa_retencion(self):
        """Calcular tasa de retención correctamente."""
        valores_raw = ["1", "2", "invalido", "4", "5"]  # 4/5 = 80%
        resultado = limpiar_valores(valores_raw)
        assert resultado.cantidad_final == 4
        assert resultado.cantidad_original == 5
        # Tasa de retención: 4/5 * 100 = 80.0%
        assert "80.0%" in resultado.auditoría
    
    def test_limpiar_valores_lista_vacia(self):
        """Limpiar lista vacía → lista vacía."""
        resultado = limpiar_valores([])
        assert resultado.valores_limpios == []
        assert resultado.cantidad_original == 0
        assert resultado.cantidad_final == 0
    
    def test_limpiar_valores_todos_invalidos(self):
        """Limpiar valores todos inválidos → lista vacía."""
        valores_raw = ["Alice", "Bob", "Charlie"]
        resultado = limpiar_valores(valores_raw)
        assert resultado.valores_limpios == []
        assert resultado.cantidad_final == 0
        assert resultado.motivos_rechazo["no_numérico"] == 3
    
    def test_limpiar_valores_auditoria_mensaje(self):
        """Mensaje de auditoría es legible."""
        valores_raw = ["1", "2", "invalido", "4"]
        resultado = limpiar_valores(valores_raw)
        assert "Registros originales: 4" in resultado.auditoría
        assert "Registros válidos: 3" in resultado.auditoría
        assert "Tasa de retención:" in resultado.auditoría


class TestValidarRango:
    """Tests para validar_rango"""
    
    def test_validar_rango_sin_limites(self):
        """Sin límites → devuelve lista intacta."""
        valores = [1.0, 2.0, 3.0]
        resultado, auditoria = validar_rango(valores)
        assert resultado == valores
        assert "Sin validación de rango" in auditoria
    
    def test_validar_rango_limite_inferior(self):
        """Filtrar por límite inferior."""
        valores = [0.5, 1.0, 2.0, 3.0]
        resultado, auditoria = validar_rango(valores, min_val=1.0)
        assert resultado == [1.0, 2.0, 3.0]
        assert "Rechazados por rango: 1" in auditoria
    
    def test_validar_rango_limite_superior(self):
        """Filtrar por límite superior."""
        valores = [1.0, 2.0, 3.0, 4.0]
        resultado, auditoria = validar_rango(valores, max_val=3.0)
        assert resultado == [1.0, 2.0, 3.0]
        assert "Rechazados por rango: 1" in auditoria
    
    def test_validar_rango_ambos_limites(self):
        """Filtrar por ambos límites."""
        valores = [0.5, 1.0, 2.0, 3.0, 4.0]
        resultado, auditoria = validar_rango(valores, min_val=1.0, max_val=3.0)
        assert resultado == [1.0, 2.0, 3.0]
        assert "Rechazados por rango: 2" in auditoria
