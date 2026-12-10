"""Lectura en vivo del Google Sheet de producción (semana con mejoras) y cálculo de métricas."""
from __future__ import annotations

import re
import urllib.request
from datetime import datetime

import streamlit as st

import procesamiento as pr
from ui import ZONA

SHEET_URL = "https://docs.google.com/spreadsheets/d/1U6_8tdekRpQ7mw2HJSWV3Vg77ZcFL-XsNN3EYEumomQ/edit?usp=sharing"
REFRESCO_S = 60


def url_sheet() -> str:
    try:
        return st.secrets.get("sheet_url", SHEET_URL)
    except Exception:  # noqa: BLE001
        return SHEET_URL


def url_export(url: str) -> str:
    m = re.search(r"/d/([A-Za-z0-9_-]+)", url)
    clave = m.group(1) if m else url.strip()
    return f"https://docs.google.com/spreadsheets/d/{clave}/export?format=xlsx"


@st.cache_data(ttl=REFRESCO_S, show_spinner="Leyendo el Google Sheet…")
def descargar(url: str) -> tuple[bytes, str]:
    req = urllib.request.Request(url_export(url), headers={"User-Agent": "Mozilla/5.0 (Dashboard CII)"})
    with urllib.request.urlopen(req, timeout=45) as r:
        datos = r.read()
    if not datos.startswith(b"PK"):
        raise RuntimeError("Google no devolvió un Excel. Verifica que el Sheet esté compartido como "
                           "«Cualquier persona con el enlace · Lector».")
    return datos, datetime.now(ZONA).strftime("%d/%m/%Y %H:%M:%S")


@st.cache_data(show_spinner=False)
def libro(datos: bytes) -> dict:
    return pr.cargar(datos)


@st.cache_data(show_spinner="Calculando métricas…")
def procesar(datos: bytes, takt: float, dist: float, plan: float, dias: tuple = ()):
    d = pr.cargar(datos)
    if dias:
        d = pr.filtrar(d, dias)
    R = pr.calcular(d, takt=takt, dist_cm=dist, jornada_plan=plan)
    return d, R, pr.hallazgos(R)


def obtener_bytes():
    """Devuelve (bytes, hora, fuente, error). Usa el archivo subido si existe."""
    sub = st.session_state.get("excel_subido")
    if sub is not None:
        return sub["bytes"], sub["hora"], f"Archivo: {sub['nombre']}", None
    try:
        b, h = descargar(url_sheet())
        return b, h, "Google Sheet en vivo", None
    except Exception as e:  # noqa: BLE001
        return None, None, None, str(e)
