import streamlit as st


def cargar_css(ruta="styles.css"):
    with open(ruta, encoding="utf-8") as archivo:
        st.markdown(f"<style>{archivo.read()}</style>", unsafe_allow_html=True)


def mostrar_encabezado(fecha_min=None, fecha_max=None):
    rango_html = ""
    if fecha_min and fecha_max:
        rango_html = f"<br><br><span style='background-color: #2563eb; color: white; padding: 4px 10px; border-radius: 5px; font-size: 0.9em;'>🗓️ Rango global de datos: {fecha_min:%d/%m/%Y} al {fecha_max:%d/%m/%Y}</span>"
        
    st.markdown(
        f"""
        <div class="hero">
            <h1>Analisis Climatico de Chile</h1>
            <p>Consulta temperaturas minimas y maximas por estacion meteorologica con datos oficiales de datos.gob.cl.{rango_html}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def mostrar_tarjetas_visuales():
    st.markdown(
        """
        <div class="visual-grid">
            <div class="visual-card" style="background-image: url('https://images.unsplash.com/photo-1504608524841-42fe6f032b4b?auto=format&fit=crop&w=900&q=80');">
                <span>Temperaturas diarias</span>
            </div>
            <div class="visual-card" style="background-image: url('https://images.unsplash.com/photo-1519692933481-e162a57d6721?auto=format&fit=crop&w=900&q=80');">
                <span>Estaciones meteorologicas</span>
            </div>
            <div class="visual-card" style="background-image: url('https://images.unsplash.com/photo-1499346030926-9a72daac6c63?auto=format&fit=crop&w=900&q=80');">
                <span>Datos abiertos</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def mostrar_fuente(url):
    st.markdown(
        f"""
        <div class="source-box">
            <strong>Fuente:</strong> Portal de Datos Abiertos del Gobierno de Chile.
            <br>
            <strong>Archivo:</strong> {url}
        </div>
        """,
        unsafe_allow_html=True,
    )
