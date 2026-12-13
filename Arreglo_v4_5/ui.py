"""Estilo, colores y utilidades compartidas del Dashboard DMAIC · Columbia Improvement Industry."""
from __future__ import annotations

import base64
import html
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# =============================================================================
# TEXTOS GENERALES QUE PUEDES EDITAR
# =============================================================================
EMPRESA = "Columbia Improvement Industry, S.A. de C.V."
EMPRESA_CORTO = "Columbia Improvement Industry"
FILOSOFIA = "Calidad que se nota al jugar"
SEDE = "Laboratorio de Ingeniería Industrial · Morelia, Michoacán"
DRIVE_URL = "https://drive.google.com/drive/folders/1Wnd9jxFlN_rZgrzccL0HXrKRfmiU5kB3?usp=sharing"
AM_C, DM_C = "#9aa3b2", "#0b3d8c"  # antes (gris) / después (marino)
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
AQUA = C_EST["E3"]

RAIZ = Path(__file__).parent
FIGURAS: list[tuple[str, str, go.Figure]] = []
TABLAS: list[tuple[str, str, pd.DataFrame]] = []


def b64(ruta: str) -> str:
    """Busca la imagen en assets/ o junto a app.py (por si se subió sin la carpeta)."""
    for p in (RAIZ / ruta, RAIZ / Path(ruta).name):
        if p.exists():
            return base64.b64encode(p.read_bytes()).decode()
    return ""


LOGO, CARRO = b64("assets/logo_cii.png"), b64("assets/carrito.png")


def aplicar_css(presentacion: bool = False):
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Open+Sans:wght@400;500;600;700&display=swap');
html {{font-size: 17px;}}
html, body, .stApp, .stMarkdown, .stMarkdown p, .stMarkdown li, label, input, textarea, button, button p, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"], [data-testid="stExpander"] summary p {{font-family: 'Open Sans', 'Segoe UI', Arial, sans-serif !important;}}
h1, h2, h3, h4 {{font-family: 'Montserrat', 'Segoe UI', sans-serif !important; color: {MARINO};}}
.block-container {{padding-top: 3.6rem; max-width: 1450px;}}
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
        border-radius: 999px; font-size: .86rem;}}
.kgrid {{display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 6px 0 14px 0;}}
.kpi {{background: white; border: 1px solid #e3e7ef; border-radius: 16px; padding: 14px 16px 12px 16px; position: relative;
       box-shadow: 0 2px 10px rgba(11,61,140,.05);}}
.kpi:before {{content:""; position:absolute; left:0; top:14px; bottom:14px; width:4px; border-radius: 0 4px 4px 0; background: var(--c);}}
.kpi .t {{color: {TINTA2}; font-size: .84rem; font-weight: 600; text-transform: uppercase; letter-spacing: .04em;}}
.kpi .v {{font-family: 'Montserrat'; font-weight: 800; font-size: 1.75rem; color: {TINTA}; line-height: 1.25;}}
.kpi .v small {{font-size: .95rem; font-weight: 600; color: {TINTA2};}}
.kpi .s {{font-size: .9rem; color: {TINTA2};}}
.estado {{display:inline-block; font-size:.72rem; font-weight:700; padding:2px 8px; border-radius:999px; margin-top:4px;}}
.ok {{background:#e5f6e8; color:#006c10;}} .alerta {{background:#fdeaea; color:#a51c1d;}} .neutro {{background:#eef2f8; color:{MARINO};}}
.hall {{background: white; border: 1px solid #e3e7ef; border-left: 5px solid {NARANJA_MARCA}; border-radius: 0 14px 14px 0;
        padding: 11px 15px; margin: 8px 0; font-size: 1rem;}}
.seccion {{font-family:'Montserrat'; font-weight:800; color:{MARINO}; font-size:1.15rem; margin: 18px 0 2px 0;
           border-bottom: 3px solid {AMBAR_MARCA}; display:inline-block; padding-bottom:2px;}}
.nota {{color:{TINTA2}; font-size:.92rem;}}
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
    st.markdown(CSS_EXTRA, unsafe_allow_html=True)
    if presentacion:
        st.markdown("<style>html {font-size: 19.5px;} .block-container {max-width: 1700px;}"
                    ".kpi .v {font-size: 2.1rem;} .hero h1 {font-size: 2.5rem;}</style>", unsafe_allow_html=True)


CSS_EXTRA = f"""<style>
.ficha {{background:white;border:1px solid #e3e7ef;border-top:4px solid var(--c);border-radius:14px;
        padding:14px 16px;margin-bottom:12px;box-shadow:0 2px 10px rgba(11,61,140,.05);}}
.ficha .ft {{font-family:Montserrat;font-weight:700;color:{MARINO};font-size:1.05rem;margin-bottom:6px;}}
.ficha .fb {{font-size:1rem;line-height:1.55;}}
.ficha ul {{margin:0;padding-left:18px;}} .ficha li {{margin:3px 0;}}
.chipz {{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px 0;}}
.chipz span {{background:#eef2f8;color:{MARINO};border:1px solid #d9e2f1;border-radius:999px;padding:5px 12px;
             font-size:.92rem;font-weight:600;}}
.mini-hero {{border-radius:18px;padding:18px 24px;margin-bottom:10px;color:white;position:relative;overflow:hidden;
              background:linear-gradient(115deg,{MARINO} 0%,#1b64be 100%);box-shadow:0 10px 26px rgba(11,61,140,.18);}}
.mini-hero:after {{content:"";position:absolute;right:-40px;top:0;width:220px;height:100%;
                   background:linear-gradient(115deg,transparent 0 30%,{AMBAR_MARCA} 30% 38%,transparent 38% 44%,{VINO} 44% 100%);}}
.mini-hero .eb {{letter-spacing:.14em;text-transform:uppercase;font-size:.72rem;opacity:.85;font-weight:600;}}
.mini-hero h2 {{color:white !important;margin:2px 0;font-size:1.7rem;font-weight:800;position:relative;z-index:1;}}
.mini-hero p {{margin:0;opacity:.92;position:relative;z-index:1;max-width:78%;}}
.pend {{background:#fff8e6;border:1px dashed {AMBAR_MARCA};border-radius:14px;padding:16px 18px;margin:10px 0;}}
.pend b {{color:{VINO};}}
.card-idx {{background:white;border:1px solid #e3e7ef;border-radius:16px;padding:16px;height:100%;
             box-shadow:0 2px 10px rgba(11,61,140,.05);border-top:5px solid var(--c);}}
.card-idx .ic {{font-family:Montserrat;font-weight:800;font-size:1.9rem;color:var(--c);}} .card-idx h4 {{margin:4px 0;font-size:1.05rem;}}
.card-idx p {{font-size:.95rem;color:{TINTA2};margin:0;}}
div[data-testid="stSegmentedControl"] button, div[role="radiogroup"] label {{font-weight:600;}}
.buscador-caja input {{font-size:1rem !important;}}
.res-busq {{font-size:.86rem;color:{TINTA2};margin:-6px 0 6px 4px;}}
.badge {{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.78rem;font-weight:700;}}
.b-ok {{background:#e5f6e8;color:#006c10;}} .b-mej {{background:#fff4d6;color:#7a5200;}}
.b-mal {{background:#fdeaea;color:#a51c1d;}} .b-na {{background:#eef2f8;color:{TINTA2};}}
.tl {{display:flex;gap:0;margin:8px 0 16px 0;}}
.tl .st {{flex:1;text-align:center;position:relative;padding-top:34px;font-size:.82rem;}}
.tl .st:before {{content:"";position:absolute;top:14px;left:0;right:0;height:4px;background:#dfe5ef;}}
.tl .st .dot {{position:absolute;top:4px;left:50%;transform:translateX(-50%);width:24px;height:24px;border-radius:50%;
              background:#dfe5ef;border:3px solid white;box-shadow:0 0 0 2px #dfe5ef;}}
.tl .st.hok .dot {{background:{BIEN};box-shadow:0 0 0 2px {BIEN};}} .tl .st.hok:before {{background:{BIEN};}}
.tl .st.hnow .dot {{background:{AMBAR_MARCA};box-shadow:0 0 0 2px {AMBAR_MARCA};}}
.tl .st b {{display:block;font-family:Montserrat;color:{MARINO};}}
.dtl {{display:flex;align-items:stretch;gap:6px;margin:2px 0 14px 0;}}
.dtl .f {{flex:1;border-radius:12px;padding:8px 10px 9px 10px;background:#eef1f6;color:#8a93a3;position:relative;
         font-family:Montserrat;font-weight:700;font-size:.82rem;line-height:1.15;border:1px solid #e1e6ee;}}
.dtl .f .l {{font-size:1.25rem;font-weight:800;display:block;}}
.dtl .f.ok {{background:{MARINO};color:white;border-color:{MARINO};}}
.dtl .f.now {{background:{AMBAR_MARCA};color:{VINO};border-color:{AMBAR_MARCA};box-shadow:0 6px 16px rgba(248,176,32,.35);}}
.dtl .f.ok:after {{content:"✓";position:absolute;right:10px;top:8px;font-size:1rem;}}
.dtl .bar {{height:6px;border-radius:6px;background:#e3e7ef;margin:-8px 0 14px 0;overflow:hidden;}}
.dtl-bar {{height:6px;border-radius:6px;background:#e3e7ef;margin:-6px 0 14px 0;overflow:hidden;}}
.dtl-bar div {{height:100%;background:linear-gradient(90deg,{MARINO},{NARANJA_MARCA},{AMBAR_MARCA});border-radius:6px;}}
.cmp {{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center;background:white;border:1px solid #e3e7ef;
       border-radius:16px;padding:12px 14px;box-shadow:0 2px 10px rgba(11,61,140,.05);height:100%;}}
.cmp .tt {{grid-column:1/4;font-size:.8rem;font-weight:700;color:{TINTA2};text-transform:uppercase;letter-spacing:.04em;}}
.cmp .a, .cmp .d {{font-family:Montserrat;font-weight:800;font-size:1.35rem;}}
.cmp .a {{color:#8a93a3;}} .cmp .d {{color:{MARINO};text-align:right;}}
.cmp .a small, .cmp .d small {{display:block;font-size:.68rem;font-weight:700;letter-spacing:.08em;}}
.cmp .ar {{font-size:1.3rem;color:{NARANJA_MARCA};font-weight:800;}}
.cmp .dl {{grid-column:1/4;font-size:.82rem;}}
.cgrid {{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:6px 0 14px 0;}}
.prob {{background:linear-gradient(115deg,#fff 0%,#fff8ea 100%);border:1px solid #f3dfb2;border-left:6px solid {VINO};
        border-radius:0 16px 16px 0;padding:14px 18px;margin:6px 0 12px 0;font-size:1.06rem;line-height:1.5;}}
.prob b {{color:{VINO};}}
</style>"""


# =============================================================================
# UTILIDADES DE PRESENTACIÓN
# =============================================================================
def estilo(fig: go.Figure, titulo: str | None = None, alto: int = 400, sub: str | None = None) -> go.Figure:
    texto = titulo
    if titulo and sub:
        texto = f"{titulo}<br><span style='font-size:13px;color:{TINTA2};font-family:Open Sans'>{sub}</span>"
    fig.update_layout(
        template="plotly_white", height=alto,
        title=dict(text=texto, x=0.01, xanchor="left", y=0.96, yref="container", yanchor="top",
                   font=dict(size=17, color=MARINO, family="Montserrat, sans-serif")) if titulo else None,
        font=dict(family="Open Sans, Segoe UI, Arial, sans-serif", size=14, color=TINTA),
        margin=dict(l=10, r=10, t=(118 if sub else 96) if titulo else 30, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="white", font_size=13, bordercolor="#d0d4dc"),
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
        st.warning(f"No se pudo dibujar «{fn.__name__.replace('_', ' ')}»: {e}")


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
        ymax = takt
        for tr in fig.data:  # que la línea del takt siempre quede a la vista
            try:
                ys = [float(v) for v in (tr.y if tr.y is not None else []) if v is not None]
                err = tr.error_y.array if getattr(tr, "error_y", None) is not None and tr.error_y.array is not None else []
                ys += [float(a) + float(b) for a, b in zip(tr.y, err)] if len(err) else []
                ymax = max([ymax] + ys)
            except (TypeError, ValueError):
                pass
        fig.update_yaxes(range=[0, ymax * 1.12])
    else:
        fig.add_vline(x=takt, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"Takt {takt:.0f} s",
                      annotation_font=dict(color=MAL, size=12))



def imagen(ruta, pie: str | None = None):
    ruta = Path(ruta)
    if not ruta.exists():
        st.info(f"Falta la imagen {ruta.name} en la carpeta assets.")
        return
    try:
        st.image(str(ruta), width="stretch", caption=pie)
    except Exception:  # noqa: BLE001
        st.image(str(ruta), use_container_width=True, caption=pie)


def boton(etiqueta, **kw):
    try:
        return st.button(etiqueta, width="stretch", **kw)
    except TypeError:
        return st.button(etiqueta, use_container_width=True, **kw)


def e(t) -> str:
    return html.escape(str(t)).replace("\n", "<br>")


def ficha(titulo: str, cuerpo: str, color: str = MARINO, icono: str = "") -> str:
    return (f'<div class="ficha" style="--c:{color}"><div class="ft">{icono} {e(titulo)}</div>'
            f'<div class="fb">{cuerpo}</div></div>')


def lista(items) -> str:
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items if str(i).strip()) + "</ul>"


def chips(items, icono="") -> str:
    return '<div class="chipz">' + "".join(f"<span>{icono} {e(i)}</span>" for i in items) + "</div>"


def mini_hero(eyebrow: str, titulo: str, sub: str = ""):
    st.markdown(f'<div class="mini-hero"><div class="eb">{e(eyebrow)}</div><h2>{e(titulo)}</h2>'
                f'<p>{e(sub)}</p></div>', unsafe_allow_html=True)


def secciones(pagina: str, opciones: list[str]) -> str:
    """Selector de sub-sección (el buscador puede fijarlo)."""
    clave = f"sec_{pagina}"
    if st.session_state.get(clave) not in opciones:
        st.session_state[clave] = opciones[0]
    if hasattr(st, "segmented_control"):
        v = st.segmented_control("Sección", opciones, key=clave, label_visibility="collapsed")
    else:
        v = st.radio("Sección", opciones, key=clave, horizontal=True, label_visibility="collapsed")
    if not v:  # si se des-selecciona, vuelve a la primera
        v = opciones[0]
    return v


def pendiente(titulo: str, esperado: list[str]):
    st.markdown(f'<div class="pend">⏳ <b>{e(titulo)}</b> · en espera de entregables{chips(esperado)}</div>',
                unsafe_allow_html=True)


def pie(texto: str = ""):
    st.markdown(f'<div class="pie">{EMPRESA} · «{FILOSOFIA}» · {SEDE}<br>{texto}</div>', unsafe_allow_html=True)


# =============================================================================
# NUEVOS COMPONENTES v4
# =============================================================================
FASES_DMAIC = [("definir", "D", "Definir"), ("medir", "M", "Medir"), ("analizar", "A", "Analizar"),
               ("mejorar", "I", "Mejorar"), ("controlar", "C", "Controlar")]


def linea_tiempo(pag: str):
    """Línea del tiempo DMAIC: se colorea hasta la fase actual (Resumen = todo completo)."""
    ids = [f[0] for f in FASES_DMAIC]
    if pag == "resumen":
        n_ok, actual = 5, None
    elif pag in ids:
        n_ok, actual = ids.index(pag), pag
    else:
        return
    celdas = []
    for i, (pid, letra, nombre) in enumerate(FASES_DMAIC):
        clase = "ok" if i < n_ok else ("now" if pid == actual else "")
        celdas.append(f'<div class="f {clase}"><span class="l">{letra}</span>{nombre}</div>')
    avance = 100 if actual is None else int(100 * (n_ok + 0.5) / 5)
    st.markdown(f'<div class="dtl">{"".join(celdas)}</div><div class="dtl-bar"><div style="width:{avance}%"></div></div>',
                unsafe_allow_html=True)


def cmp(titulo, antes, despues, unidad="", nota="", mejor=None) -> str:
    """Tarjeta antes → después. mejor: True (mejoró), False (empeoró), None (neutro)."""
    col = {True: "#006c10", False: "#a51c1d", None: TINTA2}[mejor]
    u = f" <span style='font-size:.8rem;font-weight:600'>{unidad}</span>" if unidad else ""
    return (f'<div class="cmp"><div class="tt">{titulo}</div><div class="a"><small>ANTES</small>{antes}{u}</div>'
            f'<div class="ar">→</div><div class="d"><small>DESPUÉS</small>{despues}{u}</div>'
            f'<div class="dl" style="color:{col}">{nota}</div></div>')


def cgrid(*tarjetas):
    st.markdown('<div class="cgrid">' + "".join(tarjetas) + "</div>", unsafe_allow_html=True)


def galeria(items, cols: int = 2):
    """Imágenes (p. ej., gráficas de Minitab) en cuadrícula; cada una se amplía con el botón de pantalla completa."""
    items = [it for it in items if it]
    for i in range(0, len(items), cols):
        cc = st.columns(cols)
        for c, (ruta, pie_) in zip(cc, items[i:i + cols]):
            with c:
                imagen(RAIZ / "assets" / ruta, pie_)


def enlace(etiqueta, url, **kw):
    if hasattr(st, "link_button"):
        try:
            st.link_button(etiqueta, url, width="stretch", **kw)
        except TypeError:
            st.link_button(etiqueta, url, use_container_width=True, **kw)
    else:
        st.markdown(f"[{etiqueta}]({url})")


def nota(texto):
    st.markdown(f'<div class="nota">ℹ️ {e(texto)}</div>', unsafe_allow_html=True)
