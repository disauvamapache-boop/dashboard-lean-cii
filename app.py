"""
DASHBOARD DMAIC · COLUMBIA IMPROVEMENT INDUSTRY — «Calidad que se nota al jugar»
Proyecto Lean Six Sigma · Smart Motion Vehicle (Ingeniería Industrial, ITM)

Páginas: Inicio · Definir · Medir · Analizar · Mejorar (pre / post producción) · Controlar · Resumen DMAIC.
La post producción y el resumen leen EN VIVO el Google Sheet de la semana de producción con mejoras.
"""
from __future__ import annotations

from datetime import datetime

import streamlit as st

st.set_page_config(page_title="Dashboard DMAIC · Columbia Improvement Industry", page_icon="", layout="wide",
                   initial_sidebar_state="expanded")

import buscador  # noqa: E402
import datos  # noqa: E402
import navegacion as nav  # noqa: E402
import ui  # noqa: E402
from paginas import analizar, controlar, definir, inicio, medir, mejorar, resumen  # noqa: E402

ui.FIGURAS.clear()
ui.TABLAS.clear()
ui.aplicar_css(st.session_state.get("presentacion", False))
PAG = nav.actual()

# =============================================================================
# BARRA LATERAL: logo, buscador, fuente de datos y modo presentación
# =============================================================================
with st.sidebar:
    if ui.LOGO:
        st.markdown(f'<img src="data:image/png;base64,{ui.LOGO}" style="width:100%;max-width:230px">',
                    unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:.82rem;color:{ui.TINTA2};margin:-4px 0 10px 0'><i>«{ui.FILOSOFIA}»</i></div>",
                unsafe_allow_html=True)
    st.caption("🔎 El buscador está arriba de cada página.")
    ui.enlace("📁 Entregables en Drive", ui.DRIVE_URL)
    st.toggle("Modo presentación (letra grande)", key="presentacion")
    with st.expander("Fuente de datos (semana con mejoras)"):
        sub = st.file_uploader("¿Sin internet? Sube el Excel del Sheet", type=["xlsx"],
                               help="Archivo → Descargar → Microsoft Excel (.xlsx)")
        if sub is not None:
            st.session_state["excel_subido"] = {"bytes": sub.getvalue(), "nombre": sub.name,
                                                "hora": datetime.now(ui.ZONA).strftime("%d/%m/%Y %H:%M:%S")}
        else:
            st.session_state.pop("excel_subido", None)
        if st.button("Actualizar datos ahora"):
            st.cache_data.clear()
            st.rerun()
        st.markdown(f"[Abrir el Google Sheet]({datos.url_sheet()})")
        st.caption(f"Se vuelve a leer cada {datos.REFRESCO_S} s.")

# =============================================================================
# NAVEGACIÓN SUPERIOR
# =============================================================================
buscador.widget()
cols = st.columns(len(nav.PAGINAS))
for col, (pid, ic, nom, _, desc) in zip(cols, nav.PAGINAS):
    with col:
        ui.boton(f"{ic} · {nom}" if ic else nom, key=f"nav_{pid}", type="primary" if pid == PAG else "secondary",
                 on_click=nav.ir, args=(pid,), help=desc)

# =============================================================================
# CONTENIDO DE LA PÁGINA
# =============================================================================
ui.linea_tiempo(PAG)
if PAG == "inicio":
    inicio.render()
elif PAG == "definir":
    ui.mini_hero("Fase 1 · Definir", "¿Qué problema resolvemos y para quién?",
                 "Project Charter, A3, voz del cliente (QFD → CTQ), SIPOC, VSM, diagramas del proceso y MRP.")
    definir.render()
elif PAG == "medir":
    medir.render()
elif PAG == "analizar":
    analizar.render()
elif PAG == "mejorar":
    mejorar.render()
elif PAG == "controlar":
    controlar.render()
else:
    resumen.render()

ui.pie(f"Dashboard DMAIC · {nav.INFO[PAG][3]}")
