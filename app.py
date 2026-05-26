from datetime import date, timedelta

import matplotlib.pyplot as plt
import streamlit as st

from componentes import (
    cargar_css,
    mostrar_encabezado,
    mostrar_fuente,
    mostrar_tarjetas_visuales,
)
from datos import FUENTE_DATOS, obtener_datos_clima


st.set_page_config(page_title="Clima Chile", layout="wide")

cargar_css()

try:
    df = obtener_datos_clima()
except Exception as error:
    mostrar_encabezado()
    st.error("No se pudieron obtener los datos climaticos.")
    st.exception(error)
    st.stop()

fecha_min_global = df["Fecha"].min().date()
fecha_max_global = df["Fecha"].max().date()
mostrar_encabezado(fecha_min_global, fecha_max_global)

estaciones = sorted(df["Estacion"].dropna().unique())
estacion_default = "Pichoy, Valdivia Ad."
indice_default = estaciones.index(estacion_default) if estacion_default in estaciones else 0

with st.sidebar:
    st.header("Filtros")

    estacion = st.selectbox(
        "Estacion meteorologica",
        estaciones,
        index=indice_default,
    )

    df_estacion_base = df[df["Estacion"] == estacion].sort_values("Fecha")
    fecha_minima = df_estacion_base["Fecha"].min().date()
    fecha_maxima = df_estacion_base["Fecha"].max().date()
    fecha_desde_default = max(fecha_maxima - timedelta(days=31), fecha_minima)

    fecha_desde = st.date_input(
        "Fecha desde",
        value=fecha_desde_default,
        min_value=date(1900, 1, 1),
        max_value=date(2100, 12, 31),
        format="DD/MM/YYYY",
    )
    fecha_hasta = st.date_input(
        "Fecha hasta",
        value=fecha_maxima,
        min_value=date(1900, 1, 1),
        max_value=date(2100, 12, 31),
        format="DD/MM/YYYY",
    )

    st.divider()
    st.caption(f"Datos disponibles: {fecha_minima:%d/%m/%Y} a {fecha_maxima:%d/%m/%Y}")

if fecha_desde > fecha_hasta:
    st.error("La fecha de inicio no puede ser mayor que la fecha final.")
    st.stop()

if fecha_hasta - fecha_desde > timedelta(days=31):
    st.error("Solo se puede visualizar hasta 1 mes de datos a la vez.")
    st.stop()

df_filtrado = df_estacion_base[
    (df_estacion_base["Fecha"].dt.date >= fecha_desde)
    & (df_estacion_base["Fecha"].dt.date <= fecha_hasta)
].copy()

if df_filtrado.empty:
    st.warning("No existe registro para ese ano, mes o dia en la fuente consultada.")
    st.info(
        "La fuente de datos.gob.cl usada en esta app contiene registros disponibles "
        f"entre {fecha_minima:%d-%m-%Y} y {fecha_maxima:%d-%m-%Y}."
    )
    st.stop()

df_filtrado["Fecha texto"] = df_filtrado["Fecha"].dt.strftime("%d-%m")

temp_min_promedio = df_filtrado["Temperatura minima"].mean()
temp_max_promedio = df_filtrado["Temperatura maxima"].mean()
temp_min_extrema = df_filtrado["Temperatura minima"].min()
temp_max_extrema = df_filtrado["Temperatura maxima"].max()

col_min_prom, col_max_prom, col_min_ext, col_max_ext = st.columns(4)
col_min_prom.metric("Minima promedio", f"{temp_min_promedio:.1f} C")
col_max_prom.metric("Maxima promedio", f"{temp_max_promedio:.1f} C")
col_min_ext.metric("Minima registrada", f"{temp_min_extrema:.1f} C")
col_max_ext.metric("Maxima registrada", f"{temp_max_extrema:.1f} C")

mostrar_tarjetas_visuales()
mostrar_fuente(FUENTE_DATOS)

tab_grafico, tab_tabla = st.tabs(["Grafico", "Tabla"])

with tab_grafico:
    st.subheader(f"Temperaturas en {estacion}")

    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(
        df_filtrado["Fecha texto"],
        df_filtrado["Temperatura minima"],
        marker="o",
        linewidth=2,
        label="Minima",
        color="#2563eb",
    )
    ax.plot(
        df_filtrado["Fecha texto"],
        df_filtrado["Temperatura maxima"],
        marker="o",
        linewidth=2,
        label="Maxima",
        color="#dc2626",
    )
    ax.fill_between(
        df_filtrado["Fecha texto"],
        df_filtrado["Temperatura minima"],
        df_filtrado["Temperatura maxima"],
        color="#dbeafe",
        alpha=0.55,
    )
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Temperatura (C)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

with tab_tabla:
    st.subheader("Registros filtrados")
    tabla = df_filtrado.copy()
    tabla["Fecha"] = tabla["Fecha"].dt.strftime("%d/%m/%Y")
    tabla["Diferencia termica"] = (
        tabla["Temperatura maxima"] - tabla["Temperatura minima"]
    ).round(1)
    tabla = tabla[
        [
            "Fecha",
            "Estacion",
            "Temperatura minima",
            "Temperatura maxima",
            "Diferencia termica",
        ]
    ].rename(
        columns={
            "Fecha": "Fecha",
            "Estacion": "Estacion",
            "Temperatura minima": "Minima (C)",
            "Temperatura maxima": "Maxima (C)",
            "Diferencia termica": "Diferencia (C)",
        }
    )

    st.dataframe(
        tabla.style.background_gradient(
            subset=["Minima (C)"],
            cmap="Blues",
        ).background_gradient(
            subset=["Maxima (C)"],
            cmap="Oranges",
        ),
        width="stretch",
        hide_index=True,
    )
