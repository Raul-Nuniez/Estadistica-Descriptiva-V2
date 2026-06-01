from pathlib import Path

import matplotlib.pyplot as plt


def _formatear_valor(valor: float) -> str:
    texto = f"{valor:.2f}".rstrip("0").rstrip(".")
    return texto


def _formatear_intervalo(clase: dict) -> str:
    inferior = _formatear_valor(float(clase["limite_inferior"]))
    superior = _formatear_valor(float(clase["limite_superior"]))
    return f"{inferior} - {superior}"


def _guardar(figura: plt.Figure, ruta: Path) -> str:
    figura.tight_layout()
    figura.savefig(ruta, dpi=150)
    plt.close(figura)
    return str(ruta)


def graficar_distribucion_frecuencias(
    tabla_frecuencias: list[dict],
    salida: Path,
    titulo: str,
    etiqueta_intervalos: str,
) -> str:
    if not tabla_frecuencias:
        raise ValueError("Se requiere una tabla de frecuencias para graficar.")

    etiquetas = [_formatear_intervalo(clase) for clase in tabla_frecuencias]
    frecuencias = [int(clase["frecuencia_absoluta"]) for clase in tabla_frecuencias]
    porcentajes = [float(clase["frecuencia_relativa"]) * 100 for clase in tabla_frecuencias]

    ancho = max(8, len(etiquetas) * 0.9)
    figura, eje = plt.subplots(figsize=(ancho, 6))
    barras = eje.bar(etiquetas, frecuencias, color="#4C72B0", edgecolor="black", linewidth=0.8)

    eje.set_title(titulo)
    eje.set_xlabel(etiqueta_intervalos)
    eje.set_ylabel("Frecuencia absoluta")
    eje.grid(axis="y", alpha=0.25)
    eje.tick_params(axis="x", rotation=45)

    for barra, frecuencia, porcentaje in zip(barras, frecuencias, porcentajes):
        eje.annotate(
            f"{frecuencia} ({porcentaje:.1f}%)",
            (barra.get_x() + barra.get_width() / 2, barra.get_height()),
            ha="center",
            va="bottom",
            fontsize=9,
            xytext=(0, 3),
            textcoords="offset points",
        )

    figura.tight_layout()
    figura.text(
        0.5,
        0.01,
        "Cada barra representa un intervalo; el número encima muestra frecuencia y porcentaje.",
        ha="center",
        fontsize=9,
    )
    return _guardar(figura, salida / "distribucion_frecuencias.png")


def graficar_distribucion_categorica(
    tabla_frecuencias: list[dict],
    salida: Path,
    titulo: str,
    etiqueta_variable: str,
) -> str:
    """
    Gráfica de barras horizontales para variables categóricas.
    Ordenada de mayor a menor frecuencia (la tabla ya viene ordenada así).
    Barras horizontales porque las etiquetas de categorías suelen ser largas.
    """
    if not tabla_frecuencias:
        raise ValueError("Se requiere una tabla de frecuencias para graficar.")

    categorias = [str(fila["categoria"]) for fila in tabla_frecuencias]
    frecuencias = [int(fila["frecuencia_absoluta"]) for fila in tabla_frecuencias]
    porcentajes = [float(fila["frecuencia_porcentual"]) for fila in tabla_frecuencias]

    # Invertir para que la categoría más frecuente quede arriba
    categorias = categorias[::-1]
    frecuencias = frecuencias[::-1]
    porcentajes = porcentajes[::-1]

    alto = max(5, len(categorias) * 0.6)
    figura, eje = plt.subplots(figsize=(10, alto))
    barras = eje.barh(categorias, frecuencias, color="#4C72B0", edgecolor="black", linewidth=0.8)

    eje.set_title(titulo)
    eje.set_xlabel("Frecuencia absoluta")
    eje.set_ylabel(etiqueta_variable)
    eje.grid(axis="x", alpha=0.25)

    for barra, frecuencia, porcentaje in zip(barras, frecuencias, porcentajes):
        eje.annotate(
            f"{frecuencia} ({porcentaje:.1f}%)",
            (barra.get_width(), barra.get_y() + barra.get_height() / 2),
            ha="left",
            va="center",
            fontsize=9,
            xytext=(4, 0),
            textcoords="offset points",
        )

    figura.tight_layout()
    figura.text(
        0.5,
        0.01,
        "Cada barra representa una categoría; el número muestra frecuencia y porcentaje del total.",
        ha="center",
        fontsize=9,
    )
    return _guardar(figura, salida / "distribucion_categorica.png")


def generar_todas_las_graficas(
    tabla_frecuencias: list[dict],
    salida_dir: str,
    titulo: str,
    etiqueta_intervalos: str,
    tipo_variable: str = "numérica",
) -> list[str]:
    salida = Path(salida_dir)
    salida.mkdir(parents=True, exist_ok=True)

    if tipo_variable == "categórica":
        return [graficar_distribucion_categorica(tabla_frecuencias, salida, titulo, etiqueta_intervalos)]

    return [graficar_distribucion_frecuencias(tabla_frecuencias, salida, titulo, etiqueta_intervalos)]
