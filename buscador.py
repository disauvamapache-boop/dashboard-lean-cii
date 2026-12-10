"""Buscador global del dashboard: siempre visible en la barra lateral."""
from __future__ import annotations

import unicodedata

import streamlit as st

import navegacion as nav
import pag_post as post
from paginas import definir as fd
from paginas import fases as fz
from paginas import resumen as rs


def _n(t: str) -> str:
    return unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()


def _e(pag, titulo, desc, kw, claves=None):
    return {"pag": pag, "titulo": titulo, "desc": desc, "kw": kw, "claves": claves or {}}


M_PRE = {"sec_mejorar": fz.OPC_MEJORAR[0]}
M_POST = {"sec_mejorar": fz.OPC_MEJORAR[1]}

INDICE = [
    # INICIO
    _e("inicio", "Nuestra empresa", "Quiénes somos, misión, visión, valores, equipo y organigrama",
       "empresa columbia mision vision valores filosofia calidad que se nota al jugar organigrama equipo 4.0 servicios pilares",
       {"sec_inicio": "Nuestra empresa"}),
    _e("inicio", "Cliente y reto", "Juguetes Con-Sentidos, voz del cliente y CTQ's del reto",
       "cliente juguetes con-sentidos voc voz del cliente reto memorandum ctq especificaciones validation day rampa",
       {"sec_inicio": "Cliente y reto"}),
    _e("inicio", "Índice del dashboard", "Mapa de todas las secciones", "indice mapa contenido navegacion recorrido dmaic",
       {"sec_inicio": "Índice del dashboard"}),
    # DEFINIR
    _e("definir", "Project Charter", "Problema, objetivo, Y/X, metas, alcance, beneficios, riesgos, equipo",
       "charter project problema objetivo caso de negocio alcance metas beneficios costos riesgos roles sponsor hitos y x",
       {"sec_definir": fd.OPC[0]}),
    _e("definir", "Formato A3", "Problema, situación actual, Ishikawa, contramedidas y cronograma",
       "a3 ishikawa causa raiz contramedidas seguimiento cronograma gantt t-1 situacion actual", {"sec_definir": fd.OPC[1]}),
    _e("definir", "QFD → CTQ", "Casa de la calidad de 1.er y 2.º nivel, competidores", "qfd casa de la calidad que como ctq "
       "competidores hot wheels lego physics car especificaciones", {"sec_definir": fd.OPC[2]}),
    _e("definir", "SIPOC", "Proveedores, entradas, proceso, salidas y clientes por estación",
       "sipoc proveedores entradas salidas cliente kitting", {"sec_definir": fd.OPC[3]}),
    _e("definir", "VSM (mapa de flujo de valor)", "Lead time, TVA, tiempo de ciclo vs takt 540 s",
       "vsm value stream mapa flujo de valor lead time tva takt 540 cuello de botella e5 inventario", {"sec_definir": fd.OPC[4]}),
    _e("definir", "Diagramas de operaciones y de flujo", "Secuencia de operaciones e inspecciones por estación",
       "diagrama operaciones flujo dop cursograma", {"sec_definir": fd.OPC[5]}),
    _e("definir", "MRP", "Lista de materiales, plan de compras y herramientas",
       "mrp bom lista de materiales compras costos proveedores herramientas materia prima", {"sec_definir": fd.OPC[6]}),
    # MEDIR
    *[_e("medir", o, "Fase Medir", k, {"sec_medir": o}) for o, k in zip(fz.OPC_MEDIR, [
        "linea base ppm ppk pp capacidad baseline", "gage r&r msa flexometro camara bascula repetibilidad reproducibilidad",
        "capacidad cp cpk pp ppk normalidad", "estudio de tiempos westinghouse tiempo estandar normal"])],
    # ANALIZAR
    *[_e("analizar", o, "Fase Analizar", k, {"sec_analizar": o}) for o, k in zip(fz.OPC_ANALIZAR, [
        "ishikawa causa raiz espina de pescado", "x vitales factores matriz", "dca anova un factor diseño completamente al azar",
        "correlacion mapa de calor cluster dendrograma", "regresion rlm lineal multiple", "pca componentes principales",
        "pareto 80 20", "amef fmea aiag vda riesgo"])],
    # MEJORAR · PRE
    *[_e("mejorar", f"Pre producción · {o}", "Fase Mejorar · mejoras diseñadas antes de producir", k,
         {**M_PRE, "sec_pre": o}) for o, k in zip(fz.OPC_PRE, [
            "doe diseño de experimentos factorial fraccionado 2^5-1 optimizacion minitab", "rebalanceo balanceo linea 3 estaciones takt 360",
            "kanban supermercado parte 7 kit", "5s gestion visual colores cinta", "manual visual hojas de instruccion",
            "ergonomia rodilleras"])],
    # MEJORAR · POST
    _e("mejorar", "Post producción · Resumen ejecutivo", "KPIs y hallazgos automáticos de la semana con mejoras",
       "post produccion resumen kpi hallazgos semana mejoras en vivo google sheet", {**M_POST, "sec_post": post.OPC[0]}),
    _e("mejorar", "Post producción · Tiempos y desempeño", "Tiempo de ciclo por estación, lead time, esperas, paros",
       "tiempo de ciclo takt 360 lead time fabricacion espera abastecimiento inspeccion empaque paros jornada cuello de botella e3",
       {**M_POST, "sec_post": post.OPC[1]}),
    _e("mejorar", "Post producción · Producción y productividad", "Iniciadas, terminadas, conformes, piezas/hora, WIP",
       "produccion productividad piezas hora iniciadas terminadas conformes wip inventario en proceso capacidad",
       {**M_POST, "sec_post": post.OPC[2]}),
    _e("mejorar", "Post producción · Defectos y calidad", "Pareto de defectos, scrap, retrabajos, pruebas en rampa",
       "defectos scrap retrabajo pareto calidad distancia desviacion pruebas rampa no conforme tornillo tuerca",
       {**M_POST, "sec_post": post.OPC[3]}),
    _e("mejorar", "Post producción · Desperdicios y eficiencia", "Transportes, movimientos, VA / NVA, mudas",
       "desperdicios mudas transporte movimientos va nva valor agregado eficiencia", {**M_POST, "sec_post": post.OPC[4]}),
    _e("mejorar", "Post producción · Datos", "Tablas y calidad de los datos", "datos tablas bitacora calidad de datos csv",
       {**M_POST, "sec_post": post.OPC[5]}),
    _e("mejorar", "Post producción · Exportar", "Reporte HTML de respaldo", "exportar reporte html descargar respaldo",
       {**M_POST, "sec_post": post.OPC[6]}),
    # CONTROLAR
    *[_e("controlar", o, "Fase Controlar", k, {"sec_controlar": o}) for o, k in zip(fz.OPC_CONTROLAR, [
        "plan de control", "auditoria iso 9001 19011 lista de verificacion hallazgos", "graficos de control spc"])],
    # RESUMEN
    *[_e("resumen", f"Resumen DMAIC · {o}", "Antes vs después y avance hacia la meta", k, {"sec_resumen": o})
      for o, k in zip(rs.OPC, ["antes linea base", "despues mejora resultados", "comparativo meta ctq avance tabla antes despues"])],
]


def buscar(q: str, n: int = 8) -> list[dict]:
    toks = [t for t in _n(q).split() if t]
    if not toks:
        return []
    res = []
    for it in INDICE:
        tit, kw, desc = _n(it["titulo"]), _n(it["kw"]), _n(it["desc"])
        pag = _n(nav.INFO[it["pag"]][3])
        sc, todos = 0, True
        for t in toks:
            s = 3 * (t in tit) + 2 * (t in kw) + 1 * (t in desc) + 1 * (t in pag)
            todos &= s > 0
            sc += s
        if sc:
            res.append((todos, sc, it))
    res.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [r[2] for r in res[:n]]


def _ir_y_limpiar(pag, claves):
    st.session_state["busqueda"] = ""
    nav.ir(pag, claves)


def widget():
    """Buscador en la parte superior de todas las páginas."""
    q = st.text_input("Buscar en el dashboard", key="busqueda", label_visibility="collapsed",
                      placeholder="🔎  Buscar en todo el dashboard: takt, scrap, Gage, Pareto, kanban, CTQ, E3, lead time…")
    if not q:
        return
    r = buscar(q)
    with st.container(border=True):
        if not r:
            st.caption("Sin resultados. Prueba con otra palabra (por ejemplo: «ciclo», «CTQ», «defectos»).")
            return
        st.caption(f"{len(r)} resultado(s) para «{q}» · da clic para ir")
        cols = st.columns(min(len(r), 4))
        for i, it in enumerate(r):
            ic = nav.INFO[it["pag"]][1]
            with cols[i % len(cols)]:
                kw = dict(key=f"res_{i}", on_click=_ir_y_limpiar, args=(it["pag"], it["claves"]),
                          help=f'{nav.INFO[it["pag"]][3]} · {it["desc"]}')
                try:
                    st.button(it["titulo"], width="stretch", **kw)
                except TypeError:
                    st.button(it["titulo"], use_container_width=True, **kw)
                st.markdown(f'<div class="res-busq">{nav.INFO[it["pag"]][3]}</div>', unsafe_allow_html=True)
