"""
DASHBOARD LEAN · FASE ANALIZAR — Columbia Improvement Industry
Proyecto DMAIC · Smart Motion Vehicle (Ingeniería Industrial, ITM)

Lee EN VIVO el Google Sheet del equipo (compartido como "cualquiera con el enlace").
Cada vez que se edita el Sheet, el dashboard se recalcula (cada 60 s o con el botón 🔄).
"""
from __future__ import annotations

import base64
import html
import re
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import fase_definir
import procesamiento as pr

# =============================================================================
# CONFIGURACIÓN QUE PUEDES EDITAR
# =============================================================================
SHEET_URL = "https://docs.google.com/spreadsheets/d/1U6_8tdekRpQ7mw2HJSWV3Vg77ZcFL-XsNN3EYEumomQ/edit?usp=sharing"
TITULO = "Dashboard Lean · Fase ANALIZAR"
SUBTITULO = "Smart Motion Vehicle — Desempeño de la línea en la 3.ª semana de producción"
EMPRESA = "Columbia Improvement Industry, S.A. de C.V."
SEDE = "Laboratorio de Ingeniería Industrial · Morelia, Michoacán"
REFRESCO_S = 60
ZONA = ZoneInfo("America/Mexico_City")

# =============================================================================
# IDENTIDAD VISUAL (colores de la marca + paleta validada para daltonismo)
# =============================================================================
MARINO, NARANJA_MARCA, AMBAR_MARCA, VINO = "#0b3d8c", "#f8802a", "#f8b020", "#5e1210"
C_EST = {"E1": "#1757ac", "E2": "#f47230", "E3": "#00b894", "E4": "#f2a600"}
NOM_EST = {"E1": "Estación 1", "E2": "Estación 2", "E3": "Estación 3", "E4": "Estación 4 · Inspección y empaque"}
VA_C, NVA_C = "#1757ac", "#f47230"
BIEN, MAL, GRIS = "#0aac23", "#dc3c3d", "#b9b9b9"
TINTA, TINTA2, REJILLA = "#191919", "#5f6470", "#eceef2"
AZULES = ["#0f4a96", "#1b64be", "#338ced", "#6aabf1", "#9dc8f7"]

FASES = ["Definir", "Medir", "Analizar", "Mejorar", "Controlar"]
FASES_LISTAS = {"Definir", "Analizar"}          # agrega aquí una fase cuando tenga su página
SUB_FASE = {
    "Definir": "Smart Motion Vehicle — Project Charter, QFD, SIPOC, VSM y MRP del proyecto",
    "Analizar": SUBTITULO,
}

st.set_page_config(page_title="Dashboard DMAIC · CII", page_icon="🏭", layout="wide",
                   initial_sidebar_state="expanded")
RAIZ = Path(__file__).parent


def b64(ruta: str) -> str:
    """Busca la imagen en assets/ o junto a app.py (por si se subió sin la carpeta)."""
    for p in (RAIZ / ruta, RAIZ / Path(ruta).name):
        if p.exists():
            return base64.b64encode(p.read_bytes()).decode()
    return ""


LOGO, CARRO = b64("assets/logo_cii.png"), b64("assets/carrito.png")

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
html, body, [class*="css"] {{font-family: 'Inter', 'Segoe UI', sans-serif;}}
h1, h2, h3, h4 {{font-family: 'Montserrat', 'Segoe UI', sans-serif !important; color: {MARINO};}}
.block-container {{padding-top: 1rem; max-width: 1450px;}}
.hero {{position: relative; overflow: hidden; border-radius: 22px; padding: 26px 30px; margin-bottom: 14px;
        background: linear-gradient(115deg, {MARINO} 0%, #12509f 55%, #1b64be 100%); color: white;
        box-shadow: 0 14px 34px rgba(11,61,140,.22); display: flex; align-items: center; gap: 26px;}}
.hero:before {{content: ""; position: absolute; right: -60px; top: 0; width: 360px; height: 100%;
               background: linear-gradient(115deg, transparent 0 22%, {AMBAR_MARCA} 22% 30%, transparent 30% 36%,
               {VINO} 36% 100%); opacity: .95;}}
.hero .logo {{background: white; border-radius: 16px; padding: 10px 14px; z-index: 1; flex: 0 0 auto;}}
.hero .logo img {{height: 64px; display: block;}}
.hero .txt {{z-index: 1; flex: 1 1 auto; padding-right: 150px;}}
.hero .eyebrow {{letter-spacing: .16em; text-transform: uppercase; font-size: .74rem; opacity: .85; font-weight: 600;}}
.hero h1 {{color: white !important; margin: 4px 0 4px 0; font-size: 2.05rem; line-height: 1.1; font-weight: 800;}}
.hero p {{margin: 0; opacity: .92;}}
.hero .car {{z-index: 1; flex: 0 0 auto; background: rgba(255,255,255,.95); border-radius: 50%; width: 150px; height: 150px;
             display:flex; align-items:center; justify-content:center; box-shadow: 0 0 0 6px {AMBAR_MARCA};}}
.hero .car img {{width: 128px;}}
.dmaic {{display: flex; gap: 6px; margin-top: 12px; flex-wrap: wrap;}}
.dmaic span {{padding: 4px 12px; border-radius: 8px; font-weight: 700; font-size: .76rem; background: rgba(255,255,255,.14);
              opacity: .65; font-family: 'Montserrat';}}
.dmaic span.on {{background: {AMBAR_MARCA}; color: {VINO}; opacity: 1;}}
.chips {{display:flex; gap:8px; flex-wrap:wrap; margin-top:10px;}}
.chip {{background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.28); padding: 3px 11px;
        border-radius: 999px; font-size: .78rem;}}
.kgrid {{display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 6px 0 14px 0;}}
.kpi {{background: white; border: 1px solid #e3e7ef; border-radius: 16px; padding: 14px 16px 12px 16px; position: relative;
       box-shadow: 0 2px 10px rgba(11,61,140,.05);}}
.kpi:before {{content:""; position:absolute; left:0; top:14px; bottom:14px; width:4px; border-radius: 0 4px 4px 0; background: var(--c);}}
.kpi .t {{color: {TINTA2}; font-size: .78rem; font-weight: 600; text-transform: uppercase; letter-spacing: .04em;}}
.kpi .v {{font-family: 'Montserrat'; font-weight: 800; font-size: 1.75rem; color: {TINTA}; line-height: 1.25;}}
.kpi .v small {{font-size: .95rem; font-weight: 600; color: {TINTA2};}}
.kpi .s {{font-size: .8rem; color: {TINTA2};}}
.estado {{display:inline-block; font-size:.72rem; font-weight:700; padding:2px 8px; border-radius:999px; margin-top:4px;}}
.ok {{background:#e5f6e8; color:#006c10;}} .alerta {{background:#fdeaea; color:#a51c1d;}} .neutro {{background:#eef2f8; color:{MARINO};}}
.hall {{background: white; border: 1px solid #e3e7ef; border-left: 5px solid {NARANJA_MARCA}; border-radius: 0 14px 14px 0;
        padding: 10px 14px; margin: 8px 0; font-size: .93rem;}}
.seccion {{font-family:'Montserrat'; font-weight:800; color:{MARINO}; font-size:1.15rem; margin: 18px 0 2px 0;
           border-bottom: 3px solid {AMBAR_MARCA}; display:inline-block; padding-bottom:2px;}}
.nota {{color:{TINTA2}; font-size:.82rem;}}
.stTabs [data-baseweb="tab-list"] {{gap: 6px; flex-wrap: wrap;}}
.stTabs [data-baseweb="tab"] {{background: #eef2f8; border-radius: 12px 12px 0 0; padding: 8px 16px; font-weight: 600;}}
.stTabs [aria-selected="true"] {{background: {MARINO} !important; color: white !important;}}
section[data-testid="stSidebar"] {{background: #f5f7fb;}}
div[class*="st-key-nav_"] button {{border-radius: 12px; font-family: 'Montserrat'; font-weight: 700;
    border: 1px solid #d9e2f1; background: #eef2f8; color: {MARINO}; min-height: 46px;}}
div[class*="st-key-nav_"] button:hover {{border-color: {NARANJA_MARCA}; color: {NARANJA_MARCA};}}
div[class*="st-key-nav_"] button[kind="primary"], div[class*="st-key-nav_"] button[data-testid="stBaseButton-primary"] {{
    background: {AMBAR_MARCA}; color: {VINO}; border-color: {AMBAR_MARCA}; box-shadow: 0 6px 16px rgba(248,176,32,.35);}}
div[class*="st-key-nav_"] button:disabled {{opacity: .55;}}
.pie {{text-align:center; color:{TINTA2}; font-size:.8rem; margin-top: 28px; padding-top: 12px; border-top: 1px solid #e3e7ef;}}
</style>""", unsafe_allow_html=True)

FIGURAS: list[tuple[str, str, go.Figure]] = []
TABLAS: list[tuple[str, str, pd.DataFrame]] = []


# =============================================================================
# UTILIDADES DE PRESENTACIÓN
# =============================================================================
def estilo(fig: go.Figure, titulo: str | None = None, alto: int = 400, sub: str | None = None) -> go.Figure:
    texto = titulo
    if titulo and sub:
        texto = f"{titulo}<br><span style='font-size:11.5px;color:{TINTA2};font-family:Inter'>{sub}</span>"
    fig.update_layout(
        template="plotly_white", height=alto,
        title=dict(text=texto, x=0.01, xanchor="left", y=0.985, yref="container", yanchor="top",
                   font=dict(size=15, color=MARINO, family="Montserrat, sans-serif")) if titulo else None,
        font=dict(family="Inter, Segoe UI, sans-serif", size=12.5, color=TINTA),
        margin=dict(l=10, r=10, t=(105 if sub else 88) if titulo else 30, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#d0d4dc"),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, title_text=""),
        barcornerradius=4, bargap=0.28,
    )
    fig.update_xaxes(gridcolor=REJILLA, zeroline=False, linecolor="#d0d4dc", title_font=dict(color=TINTA2))
    fig.update_yaxes(gridcolor=REJILLA, zeroline=False, linecolor="#d0d4dc", title_font=dict(color=TINTA2))
    return fig


def mostrar(fig: go.Figure, seccion: str, titulo: str):
    FIGURAS.append((seccion, titulo, fig))
    try:
        st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


def tabla(df: pd.DataFrame, seccion: str | None = None, titulo: str | None = None, alto: int | None = None):
    if seccion:
        TABLAS.append((seccion, titulo or "", df))
    kw = {"hide_index": True}
    if alto:
        kw["height"] = alto
    try:
        st.dataframe(df, width="stretch", **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, **kw)


def seguro(fn):
    """Ejecuta un bloque de la página; si algo falla, avisa sin tumbar todo el dashboard."""
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        st.warning(f"⚠️ No se pudo dibujar «{fn.__name__.replace('_', ' ')}»: {e}")


def kpi(titulo, valor, unidad="", sub="", estado=None, color=MARINO) -> str:
    est = ""
    if estado:
        clase, texto = estado
        est = f'<div class="estado {clase}">{texto}</div>'
    u = f" <small>{unidad}</small>" if unidad else ""
    return (f'<div class="kpi" style="--c:{color}"><div class="t">{titulo}</div><div class="v">{valor}{u}</div>'
            f'<div class="s">{sub}</div>{est}</div>')


def kgrid(*tarjetas):
    st.markdown('<div class="kgrid">' + "".join(tarjetas) + "</div>", unsafe_allow_html=True)


def seccion(texto):
    st.markdown(f'<div class="seccion">{texto}</div>', unsafe_allow_html=True)


def f1(x, d=1):
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:,.{d}f}"


def linea_takt(fig, takt, horizontal=True):
    if horizontal:
        fig.add_hline(y=takt, line=dict(color=MAL, dash="dash", width=2),
                      annotation_text=f"<b>Takt {takt:.0f} s</b>", annotation_position="top right",
                      annotation_font=dict(color=MAL, size=12), annotation_bgcolor="rgba(255,255,255,0.85)")
    else:
        fig.add_vline(x=takt, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"Takt {takt:.0f} s",
                      annotation_font=dict(color=MAL, size=12))


# =============================================================================
# DATOS: lectura en vivo del Google Sheet
# =============================================================================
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


@st.cache_data(show_spinner="Calculando métricas…")
def procesar(datos: bytes, takt: float, dist: float, plan: float):
    d = pr.cargar(datos)
    R = pr.calcular(d, takt=takt, dist_cm=dist, jornada_plan=plan)
    return d, R, pr.hallazgos(R)


try:
    url_activa = st.secrets.get("sheet_url", SHEET_URL)
except Exception:  # noqa: BLE001
    url_activa = SHEET_URL

with st.sidebar:
    if LOGO:
        st.markdown(f'<img src="data:image/png;base64,{LOGO}" style="width:100%;max-width:240px">',
                    unsafe_allow_html=True)
    st.markdown("#### Fuente de datos")
    subido = st.file_uploader("¿Sin internet? Sube el Excel del Sheet", type=["xlsx"],
                              help="Archivo → Descargar → Microsoft Excel (.xlsx)")
    if st.button("🔄 Actualizar datos ahora"):
        st.cache_data.clear()
        st.rerun()
    st.markdown("#### Parámetros del proceso")
    TAKT = st.number_input("Takt time (s)", min_value=1.0, value=float(pr.TAKT_S), step=10.0)
    DIST = st.number_input("Distancia por transporte (cm)", min_value=0.0, value=float(pr.DIST_TRANSPORTE_CM), step=5.0,
                           help="Mesa ↔ rampa de pruebas (Estación 4)")
    PLAN = st.number_input("Jornada planeada (min)", min_value=1.0, value=pr.JORNADA_PLAN_S / 60, step=5.0) * 60
    st.markdown(f"[📄 Abrir el Google Sheet]({url_activa})")

error = None
if subido is not None:
    BYTES, HORA, FUENTE = subido.getvalue(), datetime.now(ZONA).strftime("%d/%m/%Y %H:%M:%S"), f"Archivo: {subido.name}"
else:
    try:
        BYTES, HORA = descargar(url_activa)
        FUENTE = "Google Sheet en vivo"
    except Exception as e:  # noqa: BLE001
        error = str(e)
if error:
    st.error(f"No pude leer el Google Sheet: {error}")
    st.info("Revisa tu internet o que el Sheet siga compartido con el enlace. "
            "Mientras tanto, puedes subir el Excel desde la barra lateral.")
    st.stop()

D, R, HALL = procesar(BYTES, TAKT, DIST, PLAN)

with st.sidebar:
    st.divider()
    if subido is None:
        st.success(f"🟢 Conectado al Google Sheet\n\nÚltima lectura: **{HORA}**")
        st.caption(f"Se vuelve a leer cada {REFRESCO_S} s.")
    else:
        st.info(f"📁 Usando archivo subido: {subido.name}")

P = R["produccion"]
CR = R["ciclo_resumen"].set_index("Estación")
dias = sorted(R["jornadas"]["Día"].astype(int))
f0, f1_ = R["jornadas"]["Fecha"].min(), R["jornadas"]["Fecha"].max()
periodo = f"{f0:%d/%m/%Y} – {f1_:%d/%m/%Y}" if hasattr(f0, "strftime") else ""

# =============================================================================
# ENCABEZADO
# =============================================================================
if "fase" not in st.session_state or st.session_state["fase"] not in FASES_LISTAS:
    st.session_state["fase"] = "Analizar"
FASE = st.session_state["fase"]
titulo_h = TITULO if FASE == "Analizar" else f"Dashboard DMAIC · Fase {FASE.upper()}"
if FASE == "Definir":
    CHIPS = ('<span class="chip">🧸 Cliente: Juguetes Con-Sentidos</span><span class="chip">✅ Completada el 22/10/2026</span>'
             '<span class="chip">⏱️ Takt 540 s (línea de 6 estaciones)</span><span class="chip">👥 Equipo 1</span>'
             f'<span class="chip">📍 {SEDE}</span>')
else:
    CHIPS = (f'<span class="chip">📅 {periodo}</span><span class="chip">{len(dias)} jornadas · {R["horas_total"]:.2f} h reales</span>'
             f'<span class="chip">⏱️ Takt {TAKT:.0f} s</span><span class="chip">📍 {SEDE}</span>'
             f'<span class="chip">🔄 {FUENTE} · {HORA}</span>')
st.markdown(f"""
<div class="hero">
  {'<div class="logo"><img src="data:image/png;base64,' + LOGO + '"></div>' if LOGO else ''}
  <div class="txt">
    <div class="eyebrow">{EMPRESA}</div>
    <h1>{titulo_h}</h1>
    <p>{SUB_FASE.get(FASE, SUBTITULO)}</p>
    <div class="chips">{CHIPS}</div>
  </div>
  {'<div class="car"><img src="data:image/png;base64,' + CARRO + '"></div>' if CARRO else ''}
</div>""", unsafe_allow_html=True)


def ir_a(f):
    st.session_state["fase"] = f


nav = st.columns(len(FASES))
for col, f in zip(nav, FASES):
    lista_ = f in FASES_LISTAS
    etiqueta = f"{['①', '②', '③', '④', '⑤'][FASES.index(f)]} {f}" + ("" if lista_ else " · pronto")
    with col:
        kw = dict(key=f"nav_{f}", type="primary" if f == FASE else "secondary", disabled=not lista_,
                  on_click=ir_a, args=(f,), help=None if lista_ else "Próximamente")
        try:
            st.button(etiqueta, width="stretch", **kw)
        except TypeError:
            st.button(etiqueta, use_container_width=True, **kw)


def imagen(ruta):
    try:
        st.image(str(ruta), width="stretch")
    except Exception:  # noqa: BLE001
        st.image(str(ruta), use_container_width=True)


if FASE == "Definir":
    fase_definir.render(st, {
        "estilo": estilo, "mostrar": mostrar, "tabla": tabla, "kpi": kpi, "kgrid": kgrid, "seccion": seccion,
        "seguro": seguro, "imagen": imagen, "MARINO": MARINO, "NARANJA": NARANJA_MARCA, "AMBAR": AMBAR_MARCA,
        "VINO": VINO, "AQUA": C_EST["E3"], "MAL": MAL, "BIEN": BIEN, "TINTA2": TINTA2})
    st.markdown(f'<div class="pie">{EMPRESA} · {SEDE}<br>Proyecto DMAIC — Fase Definir (Capítulo 1, Equipo 1)</div>',
                unsafe_allow_html=True)
    st.stop()

tabs = st.tabs(["🏠 Resumen ejecutivo", "⏱️ Tiempos y desempeño", "🏭 Producción y productividad",
                "🔍 Defectos y calidad", "♻️ Desperdicios y eficiencia", "🗂️ Datos", "⬇️ Exportar"])

# =============================================================================
# 0 · RESUMEN EJECUTIVO
# =============================================================================
with tabs[0]:
    cb = R["cuello_botella"]
    pct_conf = 100 * P["Conformes"] / P["Probadas"] if P["Probadas"] else np.nan
    va_pct = R["va_nva"].loc[R["va_nva"]["Clasificación"] == "VA", "%"].sum()
    lt_med = R["lead_time"]["Lead time (s)"].mean() / 60
    wip_fin = int(R["wip_dia"].iloc[-1]) if len(R["wip_dia"]) else 0
    kgrid(
        kpi("Carros terminados", P["Inspeccionadas (E4)"], "pz", f"Iniciados: {P['Iniciadas']}", None, MARINO),
        kpi("Carros conformes", P["Conformes"], "pz", f"{f1(pct_conf)} % de los probados",
            ("ok", "Cumple") if pct_conf >= 95 else ("alerta", "Bajo la meta"), BIEN),
        kpi("Productividad", f1(R["productividad"], 2), "carros/h", f"Requerida por takt: {R['capacidad_takt']:.0f}/h",
            ("ok", "Al ritmo") if R["productividad"] >= R["capacidad_takt"] else ("alerta", "Bajo el takt"), NARANJA_MARCA),
        kpi("Cuello de botella", cb, "", f"Ciclo medio {f1(CR.loc[cb, 'Media'])} s vs takt {TAKT:.0f} s",
            ("alerta", f"{CR.loc[cb, '% del takt']:.0f} % del takt"), MAL),
        kpi("Lead time promedio", f1(lt_med), "min", "Del inicio del carro a su salida de E4", None, AMBAR_MARCA),
        kpi("WIP al cierre", wip_fin, "pz", f"Día {dias[-1]} (registro en observaciones)", None, VINO),
        kpi("Scrap / no conforme", R["scrap"]["piezas"], "pz", f"{f1(R['scrap']['pct'])} % · programados a retrabajo",
            ("alerta", "Alto") if R["scrap"]["pct"] > 5 else ("ok", "Controlado"), MAL),
        kpi("Tiempo que agrega valor", f1(va_pct), "%", "VA = fabricación y ensambles", None, VA_C),
    )
    izq, der = st.columns([1.2, 1])

    def ciclo_vs_takt():
        r = R["ciclo_resumen"]
        fig = go.Figure(go.Bar(
            x=[NOM_EST[e].split(" · ")[0] for e in r["Estación"]], y=r["Media"],
            marker_color=[C_EST[e] for e in r["Estación"]], marker_line=dict(color="white", width=2),
            error_y=dict(type="data", array=r["Desv"], color="#8a8f99", thickness=1.5, width=6),
            text=[f"<b>{v:.0f} s</b>" for v in r["Media"]], textposition="inside", insidetextanchor="start",
            textfont=dict(color="white", size=14),
            hovertemplate="%{x}<br>Ciclo medio: %{y:.1f} s<extra></extra>"))
        linea_takt(fig, TAKT)
        estilo(fig, "Ciclo promedio por estación vs takt", 440, sub="Barra de error = ±1 desviación estándar")
        fig.update_yaxes(title="Segundos", range=[0, max(r["Media"] + r["Desv"]) * 1.2])
        mostrar(fig, "Resumen", "Ciclo promedio por estación vs takt")

    with izq:
        seguro(ciclo_vs_takt)
    with der:
        st.markdown('<div class="seccion">💡 Hallazgos clave</div>', unsafe_allow_html=True)
        for ico, txt in HALL:
            st.markdown(f'<div class="hall">{ico} {txt}</div>', unsafe_allow_html=True)
        st.caption("Estos textos se reescriben solos cuando cambian los datos del Sheet.")

# =============================================================================
# 1 · TIEMPOS Y DESEMPEÑO DEL PROCESO
# =============================================================================
with tabs[1]:
    seccion("Tiempo de ciclo por estación (s)")
    tc = R["ciclo_resumen"].copy()
    tc.insert(0, "Nombre", tc["Estación"].map(NOM_EST))
    tabla(tc.round(2), "Tiempos y desempeño", "Tiempo de ciclo por estación")

    def caja_ciclos():
        fig = go.Figure()
        for e, g in R["ciclos"].groupby("Estación"):
            fig.add_trace(go.Box(y=g["Tiempo de ciclo (s)"], name=NOM_EST[e].split(" · ")[0], marker_color=C_EST[e],
                                 boxpoints="all", jitter=0.45, pointpos=0, boxmean=True, line=dict(width=2),
                                 marker=dict(size=6, opacity=.75, line=dict(color="white", width=1)),
                                 customdata=g["Ciclo"], hovertemplate="Carro %{customdata}<br>%{y:.1f} s<extra></extra>"))
        linea_takt(fig, TAKT)
        estilo(fig, "Distribución del tiempo de ciclo", 450, sub="Cada punto es un carro · línea punteada = media")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(title="Segundos")
        mostrar(fig, "Tiempos y desempeño", "Distribución del tiempo de ciclo")

    def ciclo_por_carro():
        fig = go.Figure()
        for e, g in R["ciclos"].groupby("Estación"):
            g = g.sort_values("Ciclo")
            fig.add_trace(go.Scatter(x=g["Ciclo"], y=g["Tiempo de ciclo (s)"], mode="lines+markers",
                                     name=NOM_EST[e].split(" · ")[0], line=dict(color=C_EST[e], width=2),
                                     marker=dict(size=7, line=dict(color="white", width=1.5)),
                                     hovertemplate="Carro %{x}<br>%{y:.1f} s<extra>" + e + "</extra>"))
        linea_takt(fig, TAKT)
        estilo(fig, "Tiempo de ciclo por carro y estación", 450, sub="Línea roja = takt")
        fig.update_layout(legend=dict(orientation="h", y=-0.28, yanchor="top", x=0, xanchor="left"),
                          margin=dict(b=70))
        fig.update_xaxes(title="Número de carro (ciclo)", dtick=2)
        fig.update_yaxes(title="Segundos")
        mostrar(fig, "Tiempos y desempeño", "Tiempo de ciclo por carro")

    a, b = st.columns(2)
    with a:
        seguro(caja_ciclos)
    with b:
        seguro(ciclo_por_carro)

    seccion("Tiempo de fabricación y lead time")
    lt = R["lead_time"]
    tva_hoja = np.nan
    if "TVA" in D["metricas"].columns:
        tva_hoja = pd.to_numeric(D["metricas"]["TVA"], errors="coerce").sum()
    kgrid(
        kpi("Tiempo de fabricación medio", f1(lt["Tiempo de fabricación (s)"].mean() / 60, 2), "min",
            f"{f1(lt['Tiempo de fabricación (s)'].mean())} s de trabajo por carro (E1–E4)"
            + (f" · TVA en Métricas Lean: {f1(tva_hoja)} s" if np.isfinite(tva_hoja) and tva_hoja > 0 else ""), None, VA_C),
        kpi("Lead time medio", f1(lt["Lead time (s)"].mean() / 60, 2), "min",
            f"Mín {f1(lt['Lead time (s)'].min() / 60)} · Máx {f1(lt['Lead time (s)'].max() / 60)} min", None, AMBAR_MARCA),
        kpi("Lead time mediano", f1(lt["Lead time (s)"].median() / 60, 2), "min", "Menos sensible a extremos", None, MARINO),
        kpi("Carros que cruzan jornada", int(lt["Cruza jornada"].sum()), "pz", "Lead time medido solo en tiempo de turno",
            None, VINO),
    )

    def lead_time_carro():
        fig = go.Figure([
            go.Bar(x=lt["Código"], y=lt["Lead time (s)"] / 60, name="Lead time", marker_color=MARINO,
                   hovertemplate="%{x}<br>Lead time: %{y:.1f} min<extra></extra>"),
            go.Scatter(x=lt["Código"], y=lt["Tiempo de fabricación (s)"] / 60, mode="markers", name="Tiempo de fabricación",
                       marker=dict(symbol="diamond", size=10, color=NARANJA_MARCA, line=dict(color="white", width=1.5)),
                       hovertemplate="%{x}<br>Fabricación: %{y:.1f} min<extra></extra>"),
        ])
        estilo(fig, "Lead time y tiempo de fabricación por carro", 440)
        fig.update_yaxes(title="Minutos")
        fig.update_xaxes(tickangle=-60)
        mostrar(fig, "Tiempos y desempeño", "Lead time por carro")
    seguro(lead_time_carro)
    st.markdown('<div class="nota">ℹ️ <b>Tiempo de fabricación</b> = suma del trabajo neto del carro en E1–E4. Como las estaciones '
                'fabrican sus partes en paralelo, puede ser mayor que el lead time. <b>Lead time</b> = desde la primera '
                'operación del carro en cualquier estación hasta que sale de E3, más su inspección y empaque en E4 '
                '(contando solo tiempo dentro de la jornada).</div>', unsafe_allow_html=True)
    tabla(lt.assign(**{"Lead time (min)": (lt["Lead time (s)"] / 60).round(2),
                       "Fabricación (min)": (lt["Tiempo de fabricación (s)"] / 60).round(2)}).round(2),
          "Tiempos y desempeño", "Lead time por carro", alto=260)

    seccion("Tiempo de espera, abastecimiento, inspección y empaque (s)")
    esp = R["esperas"]
    abast = esp[esp["Causa"].str.startswith("Abastecimiento")]
    ct4 = R["ct4"]
    reab = 0.0
    m = D["metricas"]
    if len(m.columns) and any("reabast" in pr.norm(c) for c in m.columns):
        col = [c for c in m.columns if "reabast" in pr.norm(c)][0]
        reab = pd.to_numeric(m[col], errors="coerce").sum()
    kgrid(
        kpi("Espera total (E1–E3)", f1(esp.loc[esp["Estación"] != "E4", "T. espera"].sum()), "s",
            f"{int((esp['Estación'] != 'E4').sum())} eventos", None, NVA_C),
        kpi("E4 esperando carros", f1(esp.loc[esp["Estación"] == "E4", "T. espera"].sum() / 60), "min",
            f"{int((esp['Estación'] == 'E4').sum())} eventos de inanición", None, MAL),
        kpi("Espera por abastecimiento", f1(abast["T. espera"].sum()), "s",
            f"{len(abast)} eventos · reabastecimiento de kit (Métricas Lean): {f1(reab)} s", None, AMBAR_MARCA),
        kpi("Inspección por carro", f1(ct4["Inspección (s)"].mean()), "s",
            "Pesado + colocado + láser + flexómetro", None, MARINO),
        kpi("Empaque por carro", f1(ct4.loc[ct4["Empacado"], "Empaque (s)"].mean()), "s",
            f"{int(ct4['Empacado'].sum())} carros empacados", None, C_EST["E3"]),
    )

    def esperas_causa():
        g = (esp.groupby("Causa").agg(n=("T. espera", "size"), s=("T. espera", "sum")).reset_index()
             .sort_values("s"))
        fig = go.Figure(go.Bar(x=g["s"] / 60, y=g["Causa"], orientation="h", marker_color=NVA_C,
                               text=[f"{n} eventos · {s / 60:.1f} min" for n, s in zip(g["n"], g["s"])],
                               textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}<br>%{x:.2f} min<extra></extra>"))
        estilo(fig, "Tiempo de espera por causa", 360)
        fig.update_xaxes(title="Minutos", range=[0, (g["s"].max() / 60) * 2.1])
        mostrar(fig, "Tiempos y desempeño", "Esperas por causa")

    def e4_desglose():
        c = ct4.sort_values("Carro")
        fig = go.Figure()
        for col, colr, nom in [("Inspección (s)", "#1757ac", "Inspección"), ("Transporte (s)", "#f47230", "Transporte"),
                               ("Empaque (s)", "#00b894", "Empaque")]:
            fig.add_trace(go.Bar(x=c["Código"], y=c[col], name=nom, marker_color=colr,
                                 marker_line=dict(color="white", width=1),
                                 hovertemplate="%{x}<br>" + nom + ": %{y:.1f} s<extra></extra>"))
        estilo(fig, "Estación 4: tiempo por carro", 360, sub="Inspección + transporte + empaque")
        fig.update_layout(barmode="stack")
        fig.update_yaxes(title="Segundos")
        fig.update_xaxes(tickangle=-60)
        mostrar(fig, "Tiempos y desempeño", "Desglose de la Estación 4")

    a, b = st.columns([1, 1.25])
    with a:
        seguro(esperas_causa)
    with b:
        seguro(e4_desglose)
    with st.expander("Ver el detalle de todas las esperas"):
        tabla(esp.round(2), "Tiempos y desempeño", "Detalle de esperas", alto=300)

    seccion("Paros programados y no programados")
    paros = R["paros"]
    pnp = paros[paros["Tipo de paro"] == "No programado"]
    jor = R["jornadas"].copy()
    kgrid(
        kpi("Paros no programados", len(pnp), "eventos", f"{f1(pnp['Duración (s)'].sum())} s medidos · "
            f"{int((~pnp['Medida']).sum())} sin medir", None, MAL),
        kpi("Paros programados", int((paros["Tipo de paro"] == "Programado").sum()), "eventos",
            "Cierre de cada jornada (fin de turno)", None, MARINO),
        kpi("Jornada real promedio", f1(jor["Duración real (s)"].mean() / 60), "min",
            f"Plan: {PLAN / 60:.0f} min por jornada", None, AMBAR_MARCA),
    )

    def jornadas_graf():
        fig = go.Figure(go.Bar(
            x=[f"Día {d}<br>{f:%d/%m}" if hasattr(f, "strftime") else f"Día {d}" for d, f in zip(jor["Día"], jor["Fecha"])],
            y=jor["Duración real (s)"] / 60, marker_color=MARINO,
            text=[f"<b>{v / 60:.0f} min</b>" for v in jor["Duración real (s)"]], textposition="inside",
            insidetextanchor="start", textfont=dict(color="white", size=13),
            hovertemplate="%{x}<br>%{y:.1f} min<extra></extra>"))
        fig.add_hline(y=PLAN / 60, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"<b>Plan {PLAN / 60:.0f} min</b>",
                      annotation_position="top left", annotation_font=dict(color=MAL),
                      annotation_bgcolor="rgba(255,255,255,0.85)")
        estilo(fig, "Duración real de cada jornada", 380, sub="De la primera a la última marca de tiempo del día")
        fig.update_yaxes(title="Minutos", range=[0, max(jor["Duración real (s)"].max(), PLAN) / 60 * 1.2])
        mostrar(fig, "Tiempos y desempeño", "Duración de jornadas")

    a, b = st.columns([1, 1.2])
    with a:
        seguro(jornadas_graf)
    with b:
        pt = paros.assign(**{"Duración (s)": paros["Duración (s)"].round(1),
                             "Ciclo": paros["Ciclo"].map(lambda c: "—" if pd.isna(c) else str(int(c)))})
        pt["Duración (s)"] = pt["Duración (s)"].map(lambda v: "—" if pd.isna(v) else f"{v:.1f}")
        pt.loc[~pt["Medida"] & (pt["Tipo de paro"] == "No programado"), "Duración (s)"] = "sin medir"
        tabla(pt[["Tipo de paro", "Estación", "Día", "Ciclo", "Duración (s)", "Causa detallada"]],
              "Tiempos y desempeño", "Paros", alto=380)
    jt = jor.assign(Inicio=jor["Inicio"].map(pr.hhmm), Fin=jor["Fin"].map(pr.hhmm),
                    **{"Duración real (min)": (jor["Duración real (s)"] / 60).round(1)})
    tabla(jt[["Día", "Fecha", "Inicio", "Fin", "Duración real (min)", "Diferencia vs plan (min)"]].round(1),
          "Tiempos y desempeño", "Jornadas")

# =============================================================================
# 2 · PRODUCCIÓN Y PRODUCTIVIDAD
# =============================================================================
with tabs[2]:
    pdia = R["produccion_dia"]
    kgrid(
        kpi("Unidades iniciadas", P["Iniciadas"], "pz", "Carros con al menos una operación", None, MARINO),
        kpi("Unidades terminadas", P["Inspeccionadas (E4)"], "pz", f"Salieron de ensamble: {P['Terminadas (salen de E3)']}",
            None, C_EST["E1"]),
        kpi("Unidades conformes", P["Conformes"], "pz", f"De {P['Probadas']} probadas en rampa", None, BIEN),
        kpi("Productividad", f1(R["productividad"], 2), "carros/h", f"Conformes: {f1(R['productividad_conformes'], 2)} carros/h",
            None, NARANJA_MARCA),
        kpi("WIP máximo registrado", int(R["wip_dia"].max()) if len(R["wip_dia"]) else 0, "pz",
            "Según observaciones de cierre", None, VINO),
    )

    def embudo():
        etiquetas = ["Iniciadas", "Terminadas", "Probadas", "Conformes", "Empacadas (registro)"]
        valores = [P["Iniciadas"], P["Inspeccionadas (E4)"], P["Probadas"], P["Conformes"], P["Empacadas (registro)"]]
        fig = go.Figure(go.Funnel(y=etiquetas, x=valores, textinfo="value+percent initial",
                                  marker=dict(color=AZULES, line=dict(color="white", width=2)),
                                  connector=dict(line=dict(color="#d0d4dc", width=1))))
        estilo(fig, "Flujo de unidades en la semana", 380)
        mostrar(fig, "Producción y productividad", "Embudo de unidades")

    def produccion_diaria():
        fig = go.Figure([
            go.Bar(x=[f"Día {d}" for d in pdia["Día"]], y=pdia["Terminadas E3"], name="Terminadas", marker_color=MARINO,
                   text=pdia["Terminadas E3"], textposition="outside", cliponaxis=False),
            go.Bar(x=[f"Día {d}" for d in pdia["Día"]], y=pdia["Conformes"], name="Conformes", marker_color=NVA_C,
                   text=pdia["Conformes"], textposition="outside", cliponaxis=False),
        ])
        estilo(fig, "Unidades terminadas y conformes por día", 380)
        fig.update_yaxes(title="Carros")
        mostrar(fig, "Producción y productividad", "Producción por día")

    a, b = st.columns(2)
    with a:
        seguro(embudo)
    with b:
        seguro(produccion_diaria)

    seccion("Productividad (piezas/hora)")

    def productividad_dia():
        x = [f"Día {d}" for d in pdia["Día"]]
        fig = go.Figure([
            go.Scatter(x=x, y=pdia["Productividad (carros/h)"], name="Terminados/h", mode="lines+markers+text",
                       line=dict(color=MARINO, width=2.5), marker=dict(size=10, line=dict(color="white", width=2)),
                       text=[f"{v:.1f}" for v in pdia["Productividad (carros/h)"]], textposition="top center"),
            go.Scatter(x=x, y=pdia["Productividad conformes (carros/h)"], name="Conformes/h", mode="lines+markers+text",
                       line=dict(color=NVA_C, width=2.5), marker=dict(size=10, line=dict(color="white", width=2)),
                       text=[f"{v:.1f}" for v in pdia["Productividad conformes (carros/h)"]], textposition="bottom center"),
        ])
        fig.add_hline(y=R["capacidad_takt"], line=dict(color=MAL, dash="dash", width=2),
                      annotation_text=f"Requerido por takt: {R['capacidad_takt']:.0f} carros/h", annotation_font=dict(color=MAL))
        estilo(fig, "Productividad diaria", 400, sub="Con la duración real de cada jornada")
        fig.update_yaxes(title="Carros por hora", range=[0, R["capacidad_takt"] * 1.25])
        mostrar(fig, "Producción y productividad", "Productividad diaria")

    def capacidad_estacion():
        pe = R["productividad_estacion"]
        x = [NOM_EST[e].split(" · ")[0] for e in pe["Estación"]]
        fig = go.Figure([
            go.Bar(x=x, y=pe["Capacidad teórica (carros/h)"], name="Capacidad (3600 / ciclo medio)", marker_color=MARINO,
                   text=[f"{v:.1f}" for v in pe["Capacidad teórica (carros/h)"]], textposition="outside", cliponaxis=False),
            go.Bar(x=x, y=pe["Productividad (carros/h)"], name="Producción real", marker_color=NVA_C,
                   text=[f"{v:.1f}" for v in pe["Productividad (carros/h)"]], textposition="outside", cliponaxis=False),
        ])
        fig.add_hline(y=R["capacidad_takt"], line=dict(color=MAL, dash="dash", width=2),
                      annotation_text="Requerido por takt", annotation_font=dict(color=MAL))
        estilo(fig, "Capacidad vs producción real", 400, sub="Carros por hora · capacidad = 3600 / ciclo medio")
        fig.update_yaxes(title="Carros por hora")
        mostrar(fig, "Producción y productividad", "Capacidad por estación")

    a, b = st.columns(2)
    with a:
        seguro(productividad_dia)
    with b:
        seguro(capacidad_estacion)
    tabla(pdia.drop(columns=["Duración real (s)"]).round(2), "Producción y productividad", "Producción y productividad por día")

    seccion("Inventario en proceso (WIP)")

    def wip_graf():
        w = R["wip_dia"]
        fig = go.Figure(go.Bar(x=[f"Día {d}" for d in w.index], y=w.values, marker_color=VINO,
                               text=w.values, textposition="outside", cliponaxis=False,
                               hovertemplate="%{x}<br>WIP: %{y} piezas<extra></extra>"))
        estilo(fig, "Piezas en proceso al cierre de cada jornada", 320)
        fig.update_yaxes(title="Piezas", range=[0, max(w.max(), 1) * 1.3])
        mostrar(fig, "Producción y productividad", "WIP por día")

    a, b = st.columns([1, 1.3])
    with a:
        seguro(wip_graf)
    with b:
        tabla(R["wip"], "Producción y productividad", "Registro de WIP")
        st.markdown('<div class="nota">El WIP se toma de las observaciones que empiezan con «WIP:», que son el registro '
                    'confiable del equipo. Si una pieza no trae número, se cuenta como 1.</div>', unsafe_allow_html=True)

# =============================================================================
# 3 · DEFECTOS Y PÉRDIDAS DE CALIDAD
# =============================================================================
with tabs[3]:
    rt = R["retrabajo"]
    kgrid(
        kpi("Defectos de proceso", int(R["pareto_defectos"]["Frecuencia"].sum()), "casos",
            f"{len(R['pareto_defectos'])} tipos distintos", None, NVA_C),
        kpi("Scrap / no conformes", R["scrap"]["piezas"], "pz", f"{f1(R['scrap']['pct'])} % de los carros probados",
            ("alerta", "Programados a retrabajo"), MAL),
        kpi("Retrabajo de producto", rt["ejecutados"], "pz", f"{rt['programados']} programados · 0 ejecutados en la semana",
            ("neutro", f"Tiempo: {f1(rt['tiempo_programados_s'])} s"), AMBAR_MARCA),
        kpi("Retrabajos en proceso", rt["en_proceso"], "casos",
            f"{f1(rt['pct_en_proceso'])} % de los carros · {f1(rt['tiempo_en_proceso_s'])} s", None, VINO),
    )

    def pareto_defectos():
        t = R["pareto_defectos"]
        vit = (t["% acumulado"] - t["%"]) < 80
        fig = go.Figure([
            go.Bar(x=t["Tipo de defecto"], y=t["%"], name="% del total", marker_color=[MARINO if v else GRIS for v in vit],
                   customdata=t["Frecuencia"], text=t["Frecuencia"], textposition="outside", cliponaxis=False,
                   hovertemplate="%{x}<br>%{customdata} casos · %{y:.1f} %<extra></extra>"),
            go.Scatter(x=t["Tipo de defecto"], y=t["% acumulado"], name="% acumulado", mode="lines+markers",
                       line=dict(color=NARANJA_MARCA, width=2.5), marker=dict(size=8, line=dict(color="white", width=2)),
                       hovertemplate="%{x}<br>Acumulado %{y:.1f} %<extra></extra>"),
        ])
        fig.add_hline(y=80, line=dict(color=MAL, dash="dot", width=1.5), annotation_text="80 %",
                      annotation_font=dict(color=MAL))
        estilo(fig, "Pareto de defectos de proceso", 480, sub="Azul = pocos vitales (≈80 % de los casos)")
        fig.update_yaxes(title="Porcentaje (%)", range=[0, 108])
        fig.update_xaxes(tickangle=-30)
        mostrar(fig, "Defectos y calidad", "Pareto de defectos de proceso")

    def defectos_estacion():
        g = R["defectos"].groupby("Estación").size().reindex(["E1", "E2", "E3"], fill_value=0)
        fig = go.Figure(go.Bar(x=[NOM_EST[e] for e in g.index], y=g.values, marker_color=[C_EST[e] for e in g.index],
                               text=g.values, textposition="outside", cliponaxis=False))
        estilo(fig, "Defectos de proceso por estación", 460)
        fig.update_yaxes(title="Casos", range=[0, max(g.max(), 1) * 1.25])
        mostrar(fig, "Defectos y calidad", "Defectos por estación")

    a, b = st.columns([1.6, 1])
    with a:
        seguro(pareto_defectos)
    with b:
        seguro(defectos_estacion)

    seccion("Calidad del producto terminado (rampa de pruebas)")

    def dispersion_pruebas():
        p = R["pruebas"]
        fig = go.Figure()
        fig.add_shape(type="rect", x0=pr.LEI_DIST, x1=pr.LES_DIST, y0=0, y1=pr.LIM_DESV, fillcolor=BIEN, opacity=.10,
                      line=dict(color=BIEN, width=1.5, dash="dot"))
        for ok, nom, col, sim in [(True, "Conforme", BIEN, "circle"), (False, "No conforme", MAL, "x")]:
            q = p[p["Cumple"] == ok]
            fig.add_trace(go.Scatter(x=q["Distancia (cm)"], y=q["Desviación (cm)"], mode="markers", name=nom,
                                     marker=dict(size=11, color=col, symbol=sim, line=dict(color="white", width=1.5)),
                                     customdata=q["Código"],
                                     hovertemplate="%{customdata}<br>Distancia %{x} cm<br>Desviación %{y} cm<extra></extra>"))
        fig.add_annotation(x=200, y=pr.LIM_DESV, text="Zona de especificación", showarrow=False, yshift=10,
                           font=dict(color="#006c10", size=11))
        estilo(fig, "Distancia vs desviación lateral por carro", 460, sub="CTQ: 200 ± 5 cm y desviación ≤ 5 cm · zona verde = cumple")
        fig.update_xaxes(title="Distancia recorrida (cm)")
        fig.update_yaxes(title="Desviación lateral (cm)")
        mostrar(fig, "Defectos y calidad", "Distancia vs desviación")

    def defectos_producto():
        t = R["defectos_producto"]
        fig = go.Figure(go.Bar(x=t["Frecuencia"], y=t["Defecto de producto"], orientation="h", marker_color=MAL,
                               text=t["Frecuencia"], textposition="outside", cliponaxis=False))
        estilo(fig, "Defectos del producto terminado", 460)
        fig.update_xaxes(title="Carros", range=[0, max(t["Frecuencia"].max(), 1) * 1.3])
        mostrar(fig, "Defectos y calidad", "Defectos de producto")

    if not R["pruebas"].empty:
        a, b = st.columns([1.6, 1])
        with a:
            seguro(dispersion_pruebas)
        with b:
            seguro(defectos_producto)
        st.markdown(f'<div class="nota">✔️ Validación: la regla «195 ≤ distancia ≤ 205 cm y desviación ≤ 5 cm» reproduce la '
                    f'columna CUMPLE del Sheet en <b>{R.get("regla_cumple_coincide", 0)} de {len(R["pruebas"])}</b> carros.</div>',
                    unsafe_allow_html=True)

    with st.expander("📋 Clasificación de defectos (para validar con el equipo)", expanded=False):
        tabla(R["defectos"].round(2), "Defectos y calidad", "Clasificación de defectos de proceso", alto=320)
        st.markdown("<div class='nota'>Las categorías salen de palabras clave en «Observaciones». Para cambiar una regla, "
                    "edita <code>REGLAS_DEFECTO</code> en <code>procesamiento.py</code>.</div>", unsafe_allow_html=True)
    with st.expander("🔁 Retrabajos registrados en proceso"):
        tabla(rt["detalle"].round(2), "Defectos y calidad", "Retrabajos en proceso")

# =============================================================================
# 4 · DESPERDICIOS Y EFICIENCIA DEL PROCESO
# =============================================================================
with tabs[4]:
    tr, mv = R["transportes"], R["movimientos"]
    seccion("Movimientos y transportes")
    kgrid(
        kpi("Transportes", tr["frecuencia"], "viajes", "Mesa ↔ rampa de pruebas (E4)", None, NVA_C),
        kpi("Distancia recorrida", f1(tr["distancia_m"]), "m", f"{f1(tr['dist_por_carro_m'], 2)} m por carro · "
            f"{R['dist_cm']:.0f} cm por viaje", None, AMBAR_MARCA),
        kpi("Tiempo en transporte", f1(tr["tiempo_s"]), "s", f"{f1(tr['tiempo_medio_s'], 2)} s por viaje", None, MARINO),
        kpi("Movimientos innecesarios", mv["frecuencia"], "eventos", f"{f1(mv['tiempo_s'])} s en esas operaciones",
            None, VINO),
    )
    a, b = st.columns(2)
    with a:
        if len(tr["por_tipo"]):
            tabla(tr["por_tipo"].rename(columns={"count": "Frecuencia", "sum": "Tiempo total (s)", "mean": "Tiempo medio (s)"})
                  .assign(**{"Distancia (m)": lambda x: x["Frecuencia"] * R["dist_cm"] / 100}).round(2),
                  "Desperdicios y eficiencia", "Transportes")
    with b:
        tabla(mv["detalle"].round(2), "Desperdicios y eficiencia", "Movimientos innecesarios", alto=260)

    seccion("Actividades que agregan y no agregan valor")
    vn = R["va_nva"]
    va_s = vn.loc[vn["Clasificación"] == "VA", "Tiempo (s)"].sum()
    nva_s = vn.loc[vn["Clasificación"] == "NVA", "Tiempo (s)"].sum()
    kgrid(
        kpi("Tiempo VA", f1(va_s / 60), "min", f"{f1(100 * va_s / (va_s + nva_s))} % del tiempo registrado", None, VA_C),
        kpi("Tiempo NVA", f1(nva_s / 60), "min", f"{f1(100 * nva_s / (va_s + nva_s))} % del tiempo registrado", None, NVA_C),
        kpi("NVA sin la ociosidad de E4", f1(100 * (nva_s - vn.iloc[2]["Tiempo (s)"]) / (va_s + nva_s - vn.iloc[2]["Tiempo (s)"])),
            "%", "Esperas, transporte, inspección y empaque", None, AMBAR_MARCA),
    )

    def va_actividad():
        v = vn.sort_values("Tiempo (s)")
        fig = go.Figure(go.Bar(x=v["Tiempo (s)"] / 60, y=v["Actividad"], orientation="h",
                               marker_color=[VA_C if c == "VA" else NVA_C for c in v["Clasificación"]],
                               text=[f"{c} · {p:.1f} %" for c, p in zip(v["Clasificación"], v["%"])],
                               textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}<br>%{x:.1f} min<extra></extra>"))
        estilo(fig, "Tiempo por actividad", 400, sub="Azul = agrega valor (VA) · naranja = no agrega valor (NVA)")
        fig.update_xaxes(title="Minutos", range=[0, v["Tiempo (s)"].max() / 60 * 1.35])
        mostrar(fig, "Desperdicios y eficiencia", "VA vs NVA por actividad")

    def va_estacion():
        e = R["va_estacion"]
        x = [NOM_EST[s].split(" · ")[0] for s in e["Estación"]]
        fig = go.Figure([
            go.Bar(x=x, y=e["VA (s)"] / 60, name="Agrega valor (VA)", marker_color=VA_C, marker_line=dict(color="white", width=2)),
            go.Bar(x=x, y=e["NVA (s)"] / 60, name="No agrega valor (NVA)", marker_color=NVA_C,
                   marker_line=dict(color="white", width=2)),
        ])
        fig.update_layout(barmode="stack")
        estilo(fig, "VA y NVA por estación", 400)
        fig.update_yaxes(title="Minutos")
        mostrar(fig, "Desperdicios y eficiencia", "VA y NVA por estación")

    a, b = st.columns([1.3, 1])
    with a:
        seguro(va_actividad)
    with b:
        seguro(va_estacion)
    tabla(vn.round(2), "Desperdicios y eficiencia", "Clasificación VA / NVA")

    seccion("Desperdicios observados por tipo (según «Tipo de ciclo»)")

    def desperdicios_graf():
        dsp = R["desperdicios"]
        orden = dsp.groupby("Desperdicio")["Tiempo (s)"].sum().sort_values(ascending=False).index.tolist()
        fig = go.Figure()
        for e in ["E1", "E2", "E3"]:
            q = dsp[dsp["Estación"] == e].set_index("Desperdicio").reindex(orden)
            fig.add_trace(go.Bar(x=orden, y=q["Tiempo (s)"].fillna(0) / 60, name=NOM_EST[e], marker_color=C_EST[e],
                                 marker_line=dict(color="white", width=2), customdata=q["Frecuencia"].fillna(0),
                                 hovertemplate="%{x}<br>%{y:.1f} min · %{customdata} eventos<extra>" + e + "</extra>"))
        fig.update_layout(barmode="stack")
        estilo(fig, "Desperdicios por tipo y estación", 420, sub="Tiempo de los ciclos marcados con algún desperdicio en «Tipo de ciclo»")
        fig.update_yaxes(title="Minutos")
        mostrar(fig, "Desperdicios y eficiencia", "Desperdicios por tipo")

    seguro(desperdicios_graf)
    tabla(R["desperdicios"].round(2), "Desperdicios y eficiencia", "Desperdicios por tipo")

# =============================================================================
# 5 · DATOS Y CALIDAD DE DATOS
# =============================================================================
with tabs[5]:
    bit = D["bitacora"]
    ct4 = R["ct4"]
    notas = pr.revisar(D, R)
    seccion("Calidad de los datos")
    for n in notas or ["✅ Sin observaciones."]:
        st.markdown(f'<div class="hall">{n}</div>', unsafe_allow_html=True)
    if len(bit):
        with st.expander("Ver celdas corregidas"):
            tabla(bit, "Datos", "Celdas corregidas")

    seccion("Explorador de datos")
    opciones = {
        "Operaciones E1–E3 (limpias)": D["ops"], "Estación 4 (por operación)": D["e4"],
        "Estación 4 (por carro)": ct4, "E4 Pruebas": D["pruebas"], "Tiempos de ciclo": R["ciclos"],
        "Lead time por carro": R["lead_time"], "Esperas": R["esperas"], "Paros": R["paros"],
        "Defectos": R["defectos"], "Métricas Lean (Sheet)": D["metricas"],
    }
    elegido = st.selectbox("Tabla", list(opciones))
    dfv = opciones[elegido]
    tabla(dfv, alto=420)
    st.download_button("⬇️ Descargar esta tabla (CSV)", dfv.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{re.sub(r'[^A-Za-z0-9]+', '_', elegido)}.csv", mime="text/csv")

# =============================================================================
# 6 · EXPORTAR
# =============================================================================
def reporte_html() -> str:
    partes, js, sec_act = [], "inline", None
    for sec, tit, fig in FIGURAS:
        if sec != sec_act:
            partes.append(f"<h2>{html.escape(sec)}</h2>")
            sec_act = sec
        partes.append(f"<div class='fig'>{fig.to_html(full_html=False, include_plotlyjs=js, config={'displaylogo': False})}</div>")
        js = False
    tablas = "".join(f"<h3>{html.escape(s)} · {html.escape(t)}</h3>"
                     f"{d.to_html(index=False, classes='t', na_rep='', float_format=lambda x: f'{x:,.2f}')}"
                     for s, t, d in TABLAS)
    hall = "".join(f"<div class='hall'>{i} {t}</div>" for i, t in HALL)
    logo = f'<img src="data:image/png;base64,{LOGO}" style="height:60px;background:#fff;border-radius:12px;padding:8px">' if LOGO else ""
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITULO} · {EMPRESA}</title><style>
body{{font-family:Inter,Segoe UI,sans-serif;margin:0;background:#f4f6fa;color:{TINTA}}}.w{{max-width:1250px;margin:auto;padding:24px}}
.hero{{background:linear-gradient(115deg,{MARINO},#1b64be);color:#fff;border-radius:20px;padding:24px 28px;display:flex;gap:20px;align-items:center;border-bottom:8px solid {AMBAR_MARCA}}}
.hero h1{{margin:4px 0;font-family:Montserrat,Segoe UI,sans-serif}} h2{{color:{MARINO};border-bottom:3px solid {AMBAR_MARCA};display:inline-block;margin-top:34px;font-family:Montserrat,Segoe UI}}
h3{{color:{TINTA2};font-size:.95rem}} .fig{{background:#fff;border:1px solid #e3e7ef;border-radius:14px;padding:10px 14px;margin:12px 0}}
.hall{{background:#fff;border-left:5px solid {NARANJA_MARCA};padding:9px 13px;margin:7px 0;border-radius:0 12px 12px 0}}
table.t{{border-collapse:collapse;width:100%;background:#fff;font-size:.82rem;margin-bottom:10px}}table.t th{{background:{MARINO};color:#fff;padding:6px;text-align:left}}
table.t td{{padding:5px 6px;border-bottom:1px solid #eef1f5}} footer{{text-align:center;color:{TINTA2};font-size:.8rem;margin:28px}}
</style></head><body><div class="w"><div class="hero">{logo}<div><div style="opacity:.85;font-size:.8rem;letter-spacing:.12em;text-transform:uppercase">{EMPRESA}</div>
<h1>{TITULO}</h1><div>{SUBTITULO} · {periodo}</div><div style="opacity:.8;font-size:.85rem;margin-top:6px">Datos leídos: {HORA} · Takt {TAKT:.0f} s</div></div></div>
<h2>Hallazgos clave</h2>{hall}{''.join(partes)}<h2>Tablas</h2>{tablas}
<footer>{EMPRESA} · Generado desde el Dashboard Lean el {datetime.now(ZONA):%d/%m/%Y %H:%M}</footer></div></body></html>"""


with tabs[6]:
    seccion("Reporte HTML de respaldo")
    st.markdown("Genera **un solo archivo .html** con todas las gráficas interactivas, los hallazgos y las tablas, con los "
                "datos de este momento. Funciona **sin internet**: es tu respaldo para la defensa o un anexo del informe.")
    if st.button("🛠️ Preparar reporte", type="primary"):
        st.session_state["rep"] = reporte_html().encode("utf-8")
        st.session_state["rep_nom"] = f"Reporte_Lean_Analizar_{datetime.now(ZONA):%Y%m%d_%H%M}.html"
    if "rep" in st.session_state:
        st.download_button("⬇️ Descargar reporte HTML", st.session_state["rep"], file_name=st.session_state["rep_nom"],
                           mime="text/html")
    st.caption(f"Incluye {len(FIGURAS)} gráficas y {len(TABLAS)} tablas.")

st.markdown(f'<div class="pie">{EMPRESA} · {SEDE}<br>Dashboard en vivo conectado al Google Sheet del equipo · '
            f'Proyecto DMAIC — Fase Analizar</div>', unsafe_allow_html=True)
