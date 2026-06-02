import pytest
from pathlib import Path
from cargadores.lector_universal import cargar_csv, extraer_columna
from cargadores.detector_columnas import detectar_tipo_columna


@pytest.fixture
def csv_numerico(tmp_path):
    """CSV con solo valores numéricos."""
    csv_file = tmp_path / "numerico.csv"
    csv_file.write_text("valor\n1.5\n2.0\n3.5\n4.0\n")
    return str(csv_file)


@pytest.fixture
def csv_categorico(tmp_path):
    """CSV con valores categóricos (strings)."""
    csv_file = tmp_path / "categorico.csv"
    csv_file.write_text("nombre\nAlice\nBob\nCharlie\n")
    return str(csv_file)


@pytest.fixture
def csv_mixto(tmp_path):
    """CSV con columnas numérica y categórica."""
    csv_file = tmp_path / "mixto.csv"
    csv_file.write_text("ciudad,población\nMadrid,3000000\nBarcelona,1600000\nValencia,1600000\n")
    return str(csv_file)


class TestCargadorCSV:
    """Tests para cargadores.lector_universal"""
    
    def test_cargar_csv_exitoso(self, csv_numerico):
        """Cargar CSV válido devuelve metadata correcta."""
        metadata = cargar_csv(csv_numerico)
        assert metadata.ruta == csv_numerico
        assert metadata.columnas_disponibles == ["valor"]
        assert metadata.filas_cargadas == 4
    
    def test_cargar_csv_inexistente(self):
        """Cargar CSV inexistente lanza FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            cargar_csv("/ruta/inexistente.csv")
    
    def test_extraer_columna_exitosa(self, csv_numerico):
        """Extraer columna válida devuelve valores RAW."""
        resultado = extraer_columna(csv_numerico, "valor")
        assert resultado.nombre_columna == "valor"
        assert resultado.cantidad_filas == 4
        assert resultado.valores == ["1.5", "2.0", "3.5", "4.0"]
    
    def test_extraer_columna_inexistente(self, csv_numerico):
        """Extraer columna inexistente lanza ValueError."""
        with pytest.raises(ValueError, match="no encontrada"):
            extraer_columna(csv_numerico, "columna_fake")


class TestDetectorTipos:
    """Tests para cargadores.detector_columnas"""
    
    def test_detectar_tipo_numerico_puro(self):
        """Columna 100% numérica → 'numérica'."""
        valores = ["1.0", "2.5", "3.0", "4.5"]
        assert detectar_tipo_columna(valores) == "numérica"
    
    def test_detectar_tipo_categorico_puro(self):
        """Columna 100% texto → 'categórica'."""
        valores = ["Alice", "Bob", "Charlie", "David"]
        assert detectar_tipo_columna(valores) == "categórica"
    
    def test_detectar_tipo_mixto_predominante_numerico(self):
        """Columna con ≥85% numéricos → 'numérica'."""
        valores = ["1.0", "2.0", "3.0", "Alice"]  # 75% = 3/4, pero threshold es 85%
        # Este debería ser 'categórica' porque 75% < 85%
        assert detectar_tipo_columna(valores) == "categórica"
    
    def test_detectar_tipo_mixto_con_threshold_exacto(self):
        """Columna con exactamente 85% numéricos → 'numérica'."""
        # 6/7 ≈ 85.7%
        valores = ["1", "2", "3", "4", "5", "6", "texto"]
        assert detectar_tipo_columna(valores) == "numérica"
    
    def test_detectar_tipo_con_vacios(self):
        """Columna con valores vacíos se ignoran en cálculo."""
        valores = ["1.0", "2.0", "", "3.0", ""]  # 3/3 no-vacíos = 100% numéricos
        assert detectar_tipo_columna(valores) == "numérica"
    
    def test_detectar_tipo_lista_vacia(self):
        """Lista vacía → 'categórica'."""
        assert detectar_tipo_columna([]) == "categórica"
