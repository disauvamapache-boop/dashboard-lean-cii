"""Mapa de páginas y navegación (botones, buscador y enlaces compartibles)."""
from __future__ import annotations

import streamlit as st

# id, ícono, nombre en botón, título, descripción corta (índice)
PAGINAS = [
    ("inicio", "", "Inicio", "Inicio", "Quiénes somos, nuestro cliente, el reto y el índice del dashboard."),
    ("definir", "1", "Definir", "Fase 1 · Definir", "Project Charter, A3, QFD → CTQ, SIPOC, VSM, diagramas y MRP."),
    ("medir", "2", "Medir", "Fase 2 · Medir", "Gage R&R, línea base del tiempo de ciclo, CTQ y métricas Lean (antes)."),
    ("analizar", "3", "Analizar", "Fase 3 · Analizar", "Causa raíz, X vitales, mapa de calor, regresión, PCA, Pareto y AMEF."),
    ("mejorar", "4", "Mejorar", "Fase 4 · Mejorar", "DOE, validación, balanceo, VSM y empaque · semana con mejoras en vivo."),
    ("controlar", "5", "Controlar", "Fase 5 · Controlar", "Plan de control, matriz de riesgos y auditoría ISO 9001."),
    ("resumen", "", "Resumen DMAIC", "Resumen DMAIC", "Antes vs después en todos los aspectos y tabla de CTQ."),
]
IDS = [p[0] for p in PAGINAS]
INFO = {p[0]: p for p in PAGINAS}


def actual() -> str:
    if "pag" not in st.session_state:
        try:
            q = st.query_params.get("p")
        except Exception:  # noqa: BLE001
            q = None
        st.session_state["pag"] = q if q in IDS else "inicio"
    return st.session_state["pag"]


def ir(pagina: str, claves: dict | None = None):
    """Cambia de página y, opcionalmente, fija sub-secciones (sec_<pagina>)."""
    st.session_state["pag"] = pagina
    for k, v in (claves or {}).items():
        st.session_state[k] = v
    try:
        st.query_params["p"] = pagina
    except Exception:  # noqa: BLE001
        pass
