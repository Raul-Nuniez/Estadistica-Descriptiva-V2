from pathlib import Path
import io
import matplotlib.pyplot as plt

PLOTLY_AVAILABLE = True
try:
    import plotly.express as px
    import plotly.graph_objects as go
except Exception:
    PLOTLY_AVAILABLE = False

import numpy as np
import pandas as pd
import streamlit as st

from aplicacion.servicio_analisis import ejecutar_analisis, ejecutar_analisis_universal
from cargadores.detector_columnas import detectar_tipo_columna
from cargadores.lector_universal import cargar_csv, extraer_columna


st.set_page_config(page_title="Estadística aplicada - GUI", layout="wide")

st.markdown(
    """
    <style>
        div[data-testid="stButton"] button {
            background: #1f7a3f !important;
            color: white !important;
            border: 1px solid #1f7a3f !important;
            border-radius: 10px !important;
            min-height: 3.1rem;
            height: 3.1rem;
            width: 100%;
        }

        div[data-testid="stButton"] button:hover {
            background: #176533 !important;
            border-color: #176533 !important;
        }

        div[data-testid="stTextInput"] input,
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
        div[data-testid="stFileUploader"] section {
            min-height: 3.1rem;
        }

        .csv-loaded {
            color: #27ae60;
            font-weight: 600;
            margin: 0.35rem 0 0.6rem 0;
        }

        div[data-testid="stExpander"] {
            margin-top: 0.5rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def _formatear_valor(valor: float) -> str:
    return f"{valor:.2f}".rstrip("0").rstrip(".")


def _formatear_intervalo(clase: dict) -> str:
    return f"{_formatear_valor(float(clase['limite_inferior']))} - {_formatear_valor(float(clase['limite_superior']))}"


def _formatear_moda(moda: list[float]) -> str:
    return ", ".join(_formatear_valor(float(valor)) for valor in moda)


def _construir_tabla_resumen(desc: dict, cantidad_datos: int) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"Medida": "Media", "Valor": str(_formatear_valor(float(desc["media"])))} ,
            {"Medida": "Mediana", "Valor": str(_formatear_valor(float(desc["mediana"])))},
            {"Medida": "Moda", "Valor": str(_formatear_moda(desc["moda"]))},
            {"Medida": "Muestra", "Valor": str(cantidad_datos)},
            {"Medida": "Varianza", "Valor": str(_formatear_valor(float(desc["varianza_poblacional"])))},
            {"Medida": "Desviación estándar", "Valor": str(_formatear_valor(float(desc["desviacion_estandar_poblacional"])))},
            {"Medida": "Desviación media", "Valor": str(_formatear_valor(float(desc["desviacion_media"])))},
            {"Medida": "Rango", "Valor": str(_formatear_valor(float(desc["rango"])))},
        ]
    )


def _construir_tabla_categorica_resumen(desc: dict, cantidad_datos: int) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"Medida": "Moda", "Valor": ", ".join(desc["moda"])},
            {"Medida": "Muestra", "Valor": str(cantidad_datos)},
            {"Medida": "Índice de concentración", "Valor": _formatear_valor(float(desc["indice_concentracion"]))},
            {"Medida": "Categorías marginales", "Valor": ", ".join(desc["categorias_marginales"]) or "Ninguna"},
        ]
    )


def save_uploaded(tmp_path: Path, uploaded) -> str:
    tmp_path.write_bytes(uploaded.getvalue())
    return str(tmp_path)


def _render_entrada_manual():
    st.subheader("Configuración (Entrada Manual)")

    col1, col2 = st.columns([4, 1])
    with col1:
        datos_input = st.text_area(
            "Ingresa valores separados por comas",
            placeholder="Ej: 5, 6, 7, 8, 9, 10, 8, 7, 6, 5",
            height=100,
            key="manual_input",
        )
    with col2:
        st.write("")
        st.write("")
        ejecutar = st.button("Calcular", key="manual_btn", use_container_width=True)

    st.divider()
    st.subheader("Resultados")

    if ejecutar:
        if not datos_input.strip():
            st.error("Ingresa al menos un valor.")
            return

        valores = []
        errores = []
        for i, valor_texto in enumerate(datos_input.split(",")):
            try:
                valores.append(float(valor_texto.strip()))
            except ValueError:
                errores.append(f"Posición {i + 1}: '{valor_texto.strip()}' no es un número válido")

        for error in errores:
            st.warning(error)

        if not valores:
            st.error("No se encontraron valores numéricos válidos.")
            return

        valores_sorted = sorted(valores)
        n = len(valores)
        media = sum(valores) / n
        mediana = valores_sorted[n // 2] if n % 2 == 1 else (valores_sorted[n // 2 - 1] + valores_sorted[n // 2]) / 2

        freq_map = {}
        for valor in valores:
            freq_map[valor] = freq_map.get(valor, 0) + 1

        max_freq = max(freq_map.values())
        modas = [valor for valor, freq in freq_map.items() if freq == max_freq]
        varianza = sum((x - media) ** 2 for x in valores) / n
        desv_std = varianza ** 0.5
        desv_media = sum(abs(x - media) for x in valores) / n
        rango = max(valores) - min(valores)

        st.success(f"Análisis completado: {n} valores procesados")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Media", f"{media:.2f}")
        col2.metric("Mediana", f"{mediana:.2f}")
        col3.metric("Moda", ", ".join([f"{valor:.2f}" for valor in modas]))
        col4.metric("Muestra", n)

        with st.expander("Estadística Descriptiva Completa", expanded=False):
            desc_data = {
                "Medida": ["Media", "Mediana", "Moda", "Rango", "Varianza", "Desviación Estándar", "Desviación Media", "Mínimo", "Máximo"],
                "Valor": [
                    f"{media:.2f}",
                    f"{mediana:.2f}",
                    ", ".join([f"{valor:.2f}" for valor in modas]),
                    f"{rango:.2f}",
                    f"{varianza:.2f}",
                    f"{desv_std:.2f}",
                    f"{desv_media:.2f}",
                    f"{min(valores):.2f}",
                    f"{max(valores):.2f}",
                ],
            }
            st.dataframe(pd.DataFrame(desc_data), width="stretch", hide_index=True)

        with st.expander("Tabla de Frecuencias", expanded=True):
            frecuencias_list = []
            for valor in sorted(freq_map.keys()):
                freq_abs = freq_map[valor]
                freq_rel = freq_abs / n
                frecuencias_list.append(
                    {
                        "Valor": valor,
                        "Frecuencia Absoluta": int(freq_abs),
                        "Frecuencia Relativa": f"{freq_rel:.4f}",
                        "% Relativo": f"{freq_rel * 100:.2f}%",
                    }
                )
            st.dataframe(pd.DataFrame(frecuencias_list), width="stretch", hide_index=True)

        with st.expander("Histograma", expanded=True):
            num_bins = max(5, int(np.sqrt(n)))
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.hist(valores, bins=num_bins, color="#4C72B0", edgecolor="black", linewidth=0.8)
            ax.axvline(media, color="red", linestyle="--", linewidth=2, label=f"Media: {media:.2f}")
            ax.axvline(mediana, color="green", linestyle="--", linewidth=2, label=f"Mediana: {mediana:.2f}")
            ax.set_title("Distribución de Frecuencias")
            ax.set_xlabel("Valores")
            ax.set_ylabel("Frecuencia")
            ax.legend()
            ax.grid(axis="y", alpha=0.25)
            fig.tight_layout()
            st.pyplot(fig)
            # Descargar gráfica como PNG
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
            buf.seek(0)
            st.download_button("Descargar gráfica (PNG)", data=buf, file_name="histograma_manual.png", mime="image/png", use_container_width=True)


def _render_modo_legacy():
    st.subheader("Entradas (PNRao)")
    rooms_file = st.file_uploader("Rooms.csv", type="csv", key="legacy_rooms")
    bookings_file = st.file_uploader("Bookings.csv", type="csv", key="legacy_bookings")
    variable = st.selectbox(
        "Variable",
        ["conteos_room_completed", "duracion_noches", "precio", "num_huespedes"],
        key="legacy_var",
    )

    st.text_input("Directorio para gráficas", value="salida_graficas", key="legacy_salida")
    salida_graficas = st.session_state.get("legacy_salida", "salida_graficas")
    ejecutar = st.button("Ejecutar análisis (Legacy)", key="legacy_btn")

    st.divider()
    st.subheader("Resultados")

    if not ejecutar:
        return

    try:
        tmp_rooms = Path("tmp_rooms.csv")
        tmp_bookings = Path("tmp_bookings.csv")

        ruta_rooms = save_uploaded(tmp_rooms, rooms_file) if rooms_file else None
        ruta_bookings = save_uploaded(tmp_bookings, bookings_file) if bookings_file else None

        if not ruta_rooms or not ruta_bookings:
            st.error("Proporciona ambos archivos CSV.")
            return

        resultado = ejecutar_analisis(ruta_rooms_csv=ruta_rooms, ruta_bookings_csv=ruta_bookings, variable=variable)
        st.success(f"Análisis completado para: **{resultado['etiqueta_variable']}**")

        desc = resultado["estadistica_descriptiva"]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Media", _formatear_valor(float(desc["media"])))
        col2.metric("Mediana", _formatear_valor(float(desc["mediana"])))
        col3.metric("Moda", _formatear_moda(desc["moda"]))
        col4.metric("Muestra", resultado["cantidad_datos"])

        with st.expander("Estadística Descriptiva Completa", expanded=False):
            st.json(resultado["estadistica_descriptiva"])
            st.markdown(f"**Número de clases (Sturges):** {resultado['numero_clases']}")

        with st.expander("Histograma de Frecuencias", expanded=True):
            etiquetas = [_formatear_intervalo(clase) for clase in resultado["tabla_frecuencias"]]
            frecuencias = [int(clase["frecuencia_absoluta"]) for clase in resultado["tabla_frecuencias"]]
            porcentajes = [float(clase["frecuencia_relativa"]) * 100 for clase in resultado["tabla_frecuencias"]]

            fig, ax = plt.subplots(figsize=(max(8, len(etiquetas) * 0.9), 6))
            barras = ax.bar(etiquetas, frecuencias, color="#4C72B0", edgecolor="black", linewidth=0.8)
            ax.set_title(resultado["titulo_distribucion"])
            ax.set_xlabel(f"Intervalos de {resultado['etiqueta_variable']}")
            ax.set_ylabel("Frecuencia absoluta")
            ax.grid(axis="y", alpha=0.25)
            ax.tick_params(axis="x", rotation=45)

            for barra, frecuencia, porcentaje in zip(barras, frecuencias, porcentajes):
                ax.annotate(
                    f"{frecuencia} ({porcentaje:.1f}%)",
                    (barra.get_x() + barra.get_width() / 2, barra.get_height()),
                    ha="center",
                    va="bottom",
                    fontsize=9,
                    xytext=(0, 3),
                    textcoords="offset points",
                )

            fig.tight_layout()
            st.pyplot(fig)

            # Botón de descarga PNG
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
            buf.seek(0)
            st.download_button("Descargar gráfica (PNG)", data=buf, file_name="distribucion_frecuencias.png", mime="image/png", use_container_width=True)

            salida_dir = Path(salida_graficas)
            salida_dir.mkdir(parents=True, exist_ok=True)
            fig.savefig(salida_dir / "distribucion_frecuencias.png", dpi=150)
            st.info(f"Gráfica guardada en: {salida_dir}")

        with st.expander("Tabla de Frecuencias (Completa)", expanded=False):
            st.dataframe(pd.DataFrame(resultado["tabla_frecuencias"]), width="stretch", hide_index=True)

    except Exception as e:
        st.error(f"Error al ejecutar el análisis: {e}")


def _render_modo_universal():
    st.subheader("Configuración (Modo Universal)")

    col1, col2 = st.columns([2, 2])
    with col1:
        csv_file = st.file_uploader("Cargar CSV", type="csv", key="universal_csv")
    with col2:
        st.text_input("Directorio para gráficas", value="salida_graficas", key="universal_salida")

    salida_graficas = st.session_state.get("universal_salida", "salida_graficas")
    ejecutar = False
    columna_seleccionada = None

    if csv_file:
        tmp_csv = Path("tmp_universal.csv")
        save_uploaded(tmp_csv, csv_file)

        try:
            metadata = cargar_csv(str(tmp_csv))
            st.markdown(f'<div class="csv-loaded">✓ CSV cargado: {metadata.filas_cargadas} filas</div>', unsafe_allow_html=True)

            tipos_columnas = {}
            for col_name in metadata.columnas_disponibles:
                resultado_extraccion = extraer_columna(str(tmp_csv), col_name)
                tipos_columnas[col_name] = detectar_tipo_columna(resultado_extraccion.valores)

            st.markdown("### Columnas disponibles detectadas")

            columnas_detectadas = list(tipos_columnas.keys())
            if columnas_detectadas:
                col_sel1, col_sel2 = st.columns([3, 1])
                with col_sel1:
                    columna_seleccionada = st.selectbox(
                        "Selecciona una columna detectada para analizar",
                        columnas_detectadas,
                        format_func=lambda c: f"{c} ({tipos_columnas[c]})",
                        key="universal_col",
                    )
                    st.caption("La aplicación decidirá automáticamente si la columna se analiza como numérica o categórica.")
                with col_sel2:
                    st.write("")
                    ejecutar = st.button("Ejecutar análisis automático", key="universal_btn", use_container_width=True)
            else:
                st.warning("No se detectaron columnas en este CSV.")

        except Exception as e:
            st.error(f"Error al cargar CSV: {e}")

    st.divider()
    st.subheader("Resultados")

    if not ejecutar:
        return

    if not csv_file:
        st.error("Carga un archivo CSV primero.")
        return

    if not columna_seleccionada:
        st.error("Selecciona una columna para analizar.")
        return

    try:
        tmp_csv = Path("tmp_universal.csv")
        resultado = ejecutar_analisis_universal(ruta_csv=str(tmp_csv), nombre_columna=columna_seleccionada)

        st.success(f"Análisis completado para: **{columna_seleccionada}**")

        audit = resultado["auditoria_limpieza"]
        tipo_variable = resultado.get("tipo_variable", "numérica")

        if tipo_variable == "numérica":
            tabla_clases = pd.DataFrame(resultado["tabla_frecuencias"])
            tabla_resumen = _construir_tabla_resumen(resultado["estadistica_descriptiva"], resultado["cantidad_datos"])

            st.subheader("Tabla de clases")
            st.dataframe(tabla_clases, width="stretch", hide_index=True)

            st.subheader("Histograma")
            etiquetas = [_formatear_intervalo(clase) for clase in resultado["tabla_frecuencias"]]
            frecuencias = [int(clase["frecuencia_absoluta"]) for clase in resultado["tabla_frecuencias"]]
            porcentajes = [float(clase["frecuencia_relativa"]) * 100 for clase in resultado["tabla_frecuencias"]]

            if PLOTLY_AVAILABLE:
                # Plotly bar chart for frequency distribution (interactive modebar includes download control)
                fig = go.Figure(data=[go.Bar(x=etiquetas, y=frecuencias, marker_color="#4C72B0")])
                fig.update_layout(title=resultado.get("titulo_distribucion"), xaxis_title=f"Intervalos de {resultado['etiqueta_variable']}", yaxis_title="Frecuencia absoluta")
                fig.update_xaxes(tickangle=45)
                for x, f, p in zip(etiquetas, frecuencias, porcentajes):
                    fig.add_annotation(x=x, y=f, text=f"{f} ({p:.1f}%)", showarrow=False, yshift=5)

                col_fig, col_dl = st.columns([8, 2])
                with col_fig:
                    st.plotly_chart(fig, use_container_width=True)
                with col_dl:
                    st.write("")
                    st.write("")
                    st.write("")

                salida_dir = Path(salida_graficas)
                salida_dir.mkdir(parents=True, exist_ok=True)
                try:
                    # save a static image as well (requires kaleido installed in env)
                    fig.write_image(str(salida_dir / "distribucion_frecuencias.png"), scale=2)
                except Exception:
                    # ignore if image backend not available
                    pass
                st.info(f"Gráfica guardada en: {salida_dir}")
            else:
                # Fallback to matplotlib static plot if plotly is not available
                fig, ax = plt.subplots(figsize=(max(8, len(etiquetas) * 0.9), 6))
                barras = ax.bar(etiquetas, frecuencias, color="#4C72B0", edgecolor="black", linewidth=0.8)
                ax.set_title(resultado["titulo_distribucion"])
                ax.set_xlabel(f"Intervalos de {resultado['etiqueta_variable']}")
                ax.set_ylabel("Frecuencia absoluta")
                ax.grid(axis="y", alpha=0.25)
                ax.tick_params(axis="x", rotation=45)
                for barra, frecuencia, porcentaje in zip(barras, frecuencias, porcentajes):
                    ax.annotate(
                        f"{frecuencia} ({porcentaje:.1f}%)",
                        (barra.get_x() + barra.get_width() / 2, barra.get_height()),
                        ha="center",
                        va="bottom",
                        fontsize=9,
                        xytext=(0, 3),
                        textcoords="offset points",
                    )
                fig.tight_layout()
                st.pyplot(fig)
                salida_dir = Path(salida_graficas)
                salida_dir.mkdir(parents=True, exist_ok=True)
                try:
                    fig.savefig(salida_dir / "distribucion_frecuencias.png", dpi=150)
                except Exception:
                    pass
                st.info(f"Gráfica guardada en: {salida_dir}")

            salida_dir = Path(salida_graficas)
            salida_dir.mkdir(parents=True, exist_ok=True)
            fig.savefig(salida_dir / "distribucion_frecuencias.png", dpi=150)
            st.info(f"Gráfica guardada en: {salida_dir}")

            st.subheader("Resumen estadístico")
            st.dataframe(tabla_resumen, width="stretch", hide_index=True)

            st.subheader("Auditoría de datos")
            col_audit_a, col_audit_b, col_audit_c = st.columns(3)
            col_audit_a.metric("Registros originales", audit["original"])
            col_audit_b.metric("Registros válidos", audit["validos"])
            col_audit_c.metric("Tasa de retención", f"{audit['tasa_retencion']:.1f}%")
            if audit["motivos_rechazo"]:
                motivos_str = " | ".join([f"{k}: {v}" for k, v in audit["motivos_rechazo"].items() if v > 0])
                st.info(f"Motivos de rechazo: {motivos_str}")

        else:
            tabla_frecuencias = pd.DataFrame(resultado["tabla_frecuencias"])
            resumen_cat = _construir_tabla_categorica_resumen(resultado["estadistica_descriptiva"], resultado["cantidad_datos"])

            st.subheader("Tabla de frecuencias categóricas")
            st.dataframe(tabla_frecuencias, width="stretch", hide_index=True)

            st.subheader("Distribución categórica")
            tabla_grafica = tabla_frecuencias.copy()
            total_datos = float(resultado["cantidad_datos"]) if resultado.get("cantidad_datos") else 0.0
            porcentaje_minimo = 1.0
            porcentaje_objetivo = 95.0

            if not tabla_grafica.empty:
                tabla_grafica["frecuencia_absoluta"] = tabla_grafica["frecuencia_absoluta"].astype(int)
                if "frecuencia_porcentual" not in tabla_grafica.columns:
                    tabla_grafica["frecuencia_porcentual"] = tabla_grafica["frecuencia_relativa"].astype(float) * 100

                mantener = []
                agrupar = []
                umbral_porcentaje = 1.0
                umbral_absoluto = 10

                for _, fila in tabla_grafica.iterrows():
                    fila_dict = fila.to_dict()
                    frecuencia_abs = int(fila_dict["frecuencia_absoluta"])
                    porcentaje = float(fila["frecuencia_porcentual"])
                    if porcentaje < umbral_porcentaje and frecuencia_abs <= umbral_absoluto:
                        agrupar.append(fila_dict)
                        continue

                    mantener.append(fila_dict)

                if agrupar:
                    agrupados_df = pd.DataFrame(agrupar)
                    otros_freq = int(agrupados_df["frecuencia_absoluta"].sum())
                    otros_pct = float(agrupados_df["frecuencia_porcentual"].sum())
                    otros_rel = (otros_freq / total_datos) if total_datos else 0.0

                    mantener.append(
                        {
                            "categoria": "Otros",
                            "frecuencia_absoluta": otros_freq,
                            "frecuencia_relativa": round(otros_rel, 4),
                            "frecuencia_porcentual": round(otros_pct, 2),
                            "frecuencia_acumulada": int(otros_freq),
                            "frecuencia_relativa_acumulada": round(min(otros_rel, 1.0), 4),
                        }
                    )
                    st.info("Se agruparon solo categorías marginales con <1% y hasta 10 registros.")

                tabla_grafica = pd.DataFrame(mantener)

            if PLOTLY_AVAILABLE:
                # Plotly categorical bar chart
                fig = go.Figure(data=[go.Bar(x=tabla_grafica["categoria"], y=tabla_grafica["frecuencia_absoluta"].astype(int), marker_color="#4C72B0")])
                titulo = resultado.get("titulo_distribucion", f"Distribución de {resultado.get('etiqueta_variable', '')}")
                fig.update_layout(title=titulo, xaxis_title=resultado.get("etiqueta_variable", ""), yaxis_title="Frecuencia absoluta")
                fig.update_xaxes(tickangle=45)
                porcentajes = tabla_grafica["frecuencia_porcentual"].astype(float) if "frecuencia_porcentual" in tabla_grafica.columns else tabla_grafica["frecuencia_relativa"].astype(float) * 100
                for x, f, p in zip(tabla_grafica["categoria"], tabla_grafica["frecuencia_absoluta"].astype(int), porcentajes):
                    fig.add_annotation(x=x, y=int(f), text=f"{int(f)} ({float(p):.1f}%)", showarrow=False, yshift=5)

                col_sp_left,col_fig, col_sp_right = st.columns([0.5, 9, 0.5])
                with col_fig:
                    st.plotly_chart(fig, width= "stretch")
                

                salida_dir = Path(salida_graficas)
                salida_dir.mkdir(parents=True, exist_ok=True)
                try:
                    fig.write_image(str(salida_dir / "distribucion_categorica.png"), scale=2)
                except Exception:
                    pass
                st.info(f"Gráfica guardada en: {salida_dir}")
            else:
                # Fallback to matplotlib
                fig, ax = plt.subplots(figsize=(max(12, len(tabla_grafica) * 1.9), 6))
                barras = ax.bar(tabla_grafica["categoria"], tabla_grafica["frecuencia_absoluta"].astype(int), color="#4C72B0", edgecolor="black", linewidth=0.8)
                titulo = resultado.get("titulo_distribucion", f"Distribución de {resultado.get('etiqueta_variable', '')}")
                ax.set_title(titulo)
                ax.set_xlabel(resultado.get("etiqueta_variable", ""))
                ax.set_ylabel("Frecuencia absoluta")
                ax.grid(axis="y", alpha=0.25)
                ax.tick_params(axis="x", rotation=45)

                porcentajes = tabla_grafica["frecuencia_porcentual"].astype(float) if "frecuencia_porcentual" in tabla_grafica.columns else tabla_grafica["frecuencia_relativa"].astype(float) * 100
                for barra, frecuencia, porcentaje in zip(barras, tabla_grafica["frecuencia_absoluta"].astype(int), porcentajes):
                    ax.annotate(
                        f"{frecuencia} ({porcentaje:.1f}%)",
                        (barra.get_x() + barra.get_width() / 2, barra.get_height()),
                        ha="center",
                        va="bottom",
                        fontsize=9,
                        xytext=(0, 3),
                        textcoords="offset points",
                    )
                fig.tight_layout()
                st.pyplot(fig)
                salida_dir = Path(salida_graficas)
                salida_dir.mkdir(parents=True, exist_ok=True)
                try:
                    fig.savefig(salida_dir / "distribucion_categorica.png", dpi=150)
                except Exception:
                    pass
                st.info(f"Gráfica guardada en: {salida_dir}")

            st.subheader("Resumen categórico")
            st.dataframe(resumen_cat, width="stretch", hide_index=True)

            st.subheader("Auditoría de datos")
            col_audit_a, col_audit_b, col_audit_c = st.columns(3)
            col_audit_a.metric("Registros originales", audit["original"])
            col_audit_b.metric("Registros válidos", audit["validos"])
            col_audit_c.metric("Tasa de retención", f"{audit['tasa_retencion']:.1f}%")
            if audit["nulos_descartados"]:
                st.info(f"Nulos descartados: {audit['nulos_descartados']}")

    except Exception as e:
        st.error(f"Error al ejecutar análisis: {e}")


st.title("Estadística aplicada — Interfaz gráfica")

st.markdown("### Selecciona modo de análisis")
col_tab1, col_tab2, col_tab3 = st.columns(3)

if "modo" not in st.session_state:
    st.session_state.modo = "Entrada Manual"

with col_tab1:
    if st.button("Entrada Manual", use_container_width=True, key="btn_manual"):
        st.session_state.modo = "Entrada Manual"

with col_tab2:
    st.empty()

with col_tab3:
    if st.button("Modo Universal (CSV Flexible)", use_container_width=True, key="btn_universal"):
        st.session_state.modo = "Modo Universal (CSV Flexible)"

st.divider()

if st.session_state.modo == "Entrada Manual":
    _render_entrada_manual()
elif st.session_state.modo == "Modo PNRao Legacy":
    _render_modo_legacy()
else:
    _render_modo_universal()

st.markdown("---")

st.markdown(
    """
    <div style="
        width:100%;
        background-color:#ffffff;
        border-top:2px solid #e6e6e6;
        color:#333333;
        font-size:13px;
        text-align:center;
        padding:16px 8px;
        margin-top:40px;
    ">
        <div style="font-weight:700;">
            Estadística Aplicada – Estadística Descriptiva
        </div>
        <div>
            Núñez Pérez Raúl Armando
        </div>
        <div>
            Tecnológico Nacional de México – Campus ITIZ
        </div>
        <div>
            <a href="mailto:raulnuniez@gmail.com">raulnuniez@gmail.com</a>
        </div>
        <div style="margin-top:6px; font-style:italic; font-size:12px;">
            Uso académico – todos los derechos reservados
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)