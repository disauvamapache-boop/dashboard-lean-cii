"""Mapa de páginas y navegación (botones, buscador y enlaces compartibles)."""
from __future__ import annotations

import streamlit as st

# id, ícono, nombre en botón, título, descripción corta (índice)
PAGINAS = [
    ("inicio", "🏠", "Inicio", "Inicio", "Quiénes somos, nuestro cliente, el reto y el índice del dashboard."),
    ("definir", "①", "Definir", "Fase 1 · Definir", "Project Charter, A3, QFD → CTQ, SIPOC, VSM, diagramas y MRP."),
    ("medir", "②", "Medir", "Fase 2 · Medir", "Sistema de medición (Gage R&R), línea base y capacidad del proceso."),
    ("analizar", "③", "Analizar", "Fase 3 · Analizar", "Causas raíz y X vitales: estadística, regresión, PCA, Pareto."),
    ("mejorar", "④", "Mejorar", "Fase 4 · Mejorar", "Pre producción (diseño de mejoras) y post producción (semana con mejoras, en vivo)."),
    ("controlar", "⑤", "Controlar", "Fase 5 · Controlar", "Plan de control y auditoría del proceso (ISO 9001 / ISO 19011)."),
    ("resumen", "📊", "Resumen DMAIC", "Resumen DMAIC", "Antes vs después de la mejora y avance hacia la meta de cada CTQ."),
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
