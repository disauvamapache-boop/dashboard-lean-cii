"""RESUMEN DMAIC — antes (AM, semana 2) vs después (DM, semana 3) en todos los aspectos, y tabla de CTQ.

Fuentes: carpetas Medición, Mejora y Comparación (entregables) + Google Sheet en vivo de la semana con mejoras.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import datos
import procesamiento as pr
from paginas import datos_fases as D
from paginas import spc
from ui import (AM_C, AMBAR_MARCA, AQUA, BIEN, C_EST, DM_C, GRIS, MAL, MARINO, NARANJA_MARCA, TINTA2, VINO, cgrid, cmp, e,
                estilo, galeria, kgrid, kpi, mini_hero, mostrar, nota, seccion, secciones, seguro)

OPC = ["Antes (AM)", "Después (DM)", "Comparativo AM vs DM", "Tabla de CTQs"]
ASPECTOS = ["Capacidad del proceso", "Gráficas de control", "CTQ del producto", "Fallas y retrabajos", "Costos",
            "Impacto económico ($)",
            "WIP e inventario", "Flujo, VSM y layout"]
AM, DM = D.TC["AM"], D.TC["DM"]
CA, CD = D.COSTOS["AM"], D.COSTOS["DM"]

# CTQ, meta, AM, DM, cambio, clase (ok / mej / mal / na), texto de estado
CTQ_TABLA = [
    ("Distancia recorrida", "200 ± 5 cm", "5.9 % en spec · Cnpk −0.57", "70.0 % en spec · Ppk 0.20", "+64.1 pp", "mej",
     "Mejoró, sin meta"),
    ("Desviación lateral", "≤ 5 cm", "29.4 % en spec · Cnpk −0.05", "82.5 % en spec · Ppk 0.31", "+53.1 pp", "mej",
     "Mejoró, sin meta"),
    ("Tiempo de recorrido", "Estable", "52.9 % en spec · Cnpk 0.33", "100 % en spec · estable · Ppk 1.00", "+47.1 pp", "ok",
     "Cumple"),
    ("Scrap", "< 5 %", "94.44 % (17 de 18)", "37.5 % (15 de 40)", "−56.9 pp", "mej", "Mejoró, sin meta"),
    ("Productividad", "≥ 5 pz/h", "4.5 pz/h · 0.27 conformes/h", "8.0 pz/h · 5.0 conformes/h", "+77 %", "ok", "Cumple"),
    ("Número de estaciones", "6 (solo antes de la mejora)", "6 + kitting", "4 (3 + inspección)", "−2", "ok", "Cumple"),
    ("Capacidad del proceso", "Cp, Cpk ≥ 1.33", "Cp 0.92 · Cpk 0.04", "Cp 1.28 · Cpk 1.27", "+1.23 Cpk", "mej",
     "Casi en meta"),
    ("Variabilidad", "Mínima, bajo control", "σ 77.73 s · estable", "σ 67.19 s · estable", "−13.6 %", "mej", "Mejoró"),
    ("Seguridad estructural", "0 desprendimientos", "Hasta 23 en 18 carritos", "{caidas} caídas de piezas en 40 carritos",
     "{cambio}", "mej", "Mejoró, sin meta"),
    ("Empaque", "Resistente y sustentable", "Sin evaluar", "90.4 % cartón · 7.9 % plástico", "—", "ok", "Cumple"),
]
CLASE = {"ok": "b-ok", "mej": "b-mej", "mal": "b-mal", "na": "b-na"}


def _plano(html: str) -> str:
    """Quita la sangría para que Markdown no lo trate como bloque de código."""
    return "".join(l.strip() for l in html.splitlines())


def _vivo():
    """Lee el Google Sheet de la semana con mejoras (Industria 4.0)."""
    BYTES, HORA, FUENTE, err = datos.obtener_bytes()
    if err:
        return None, HORA, err
    _, R, _ = datos.procesar(BYTES, pr.TAKT_S, pr.DIST_TRANSPORTE_CM, pr.JORNADA_PLAN_S, ())
    return R, HORA, None


def normal(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * np.sqrt(2 * np.pi))


def g_campanas():
    x = np.linspace(150, 1050, 500)
    fig = go.Figure()
    for k, col, nom in (("AM", AM_C, "Antes · semana 2"), ("DM", DM_C, "Después · semana 3")):
        t = D.TC[k]
        fig.add_scatter(x=x, y=normal(x, t["media"], t["s_lp"]), fill="tozeroy", mode="lines", name=nom,
                        line=dict(color=col, width=3), hovertemplate=f"{nom}<br>%{{x:.0f}} s<extra></extra>")
    for v, t in ((D.LEI_TC, "LEI 240"), (D.LES_TC, "LES 720")):
        fig.add_vline(x=v, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"<b>{t}</b>",
                      annotation_font_color=MAL)
    fig.add_vline(x=D.NOM_TC, line=dict(color=BIEN, dash="dot"), annotation_text="Nominal 480",
                  annotation_position="bottom right", annotation_font_color=BIEN)
    fig.update_xaxes(title="Tiempo de ciclo (s)"); fig.update_yaxes(showticklabels=False, title="Densidad")
    mostrar(estilo(fig, "El proceso se centró: −231 s en la media", 400,
                   "Normal ajustada · μ 709.93 → 478.80 s · σ 77.73 → 67.19 s"), "Resumen", "Campanas")


def g_indices():
    idx = ["Cp", "Cpk", "Pp", "Ppk"]
    fig = go.Figure()
    for k, col, nom in (("AM", AM_C, "Antes"), ("DM", DM_C, "Después")):
        v = [D.TC[k][i.lower()] for i in idx]
        fig.add_bar(x=idx, y=v, name=nom, marker_color=col, text=[f"{x:.2f}" for x in v], textposition="outside")
    fig.add_hline(y=1.33, line=dict(color=BIEN, dash="dash", width=2), annotation_text="<b>Meta 1.33</b>",
                  annotation_font_color=BIEN)
    fig.update_yaxes(range=[0, 1.6])
    mostrar(estilo(fig, "Índices de capacidad", 400, "Tiempo de ciclo · LEI 240 / LES 720 s"), "Resumen", "Índices")


def render():
    mini_hero("Resumen DMAIC", "¿Cuánto mejoró nuestro proceso?",
              "Antes de la mejora (AM · semana 2) contra después de la mejora (DM · semana 3).")
    SEC = secciones("resumen", OPC)

    if SEC == OPC[0]:
        kgrid(kpi("Capacidad (Cpk)", f"{AM['cpk']:.2f}", "", "Tiempo de ciclo · media 709.93 s", ("alerta", "Meta ≥ 1.33"), MAL),
              kpi("Scrap", "94.44", "%", "17 de 18 carritos", ("alerta", "Meta < 5 %"), VINO),
              kpi("Defectos esperados", f"{AM['ppm_lp']:,.0f}", "PPM", "Nivel Z = 0.13 σ", None, NARANJA_MARCA),
              kpi("Lead time", "9.73", "días", "26.9 semanas para 25 buenos", None, AMBAR_MARCA),
              kpi("Costo unitario absorbido", f"${CA['absorbido']:,.0f}", "", "1 carrito conforme", None, MARINO))

        def tc():
            v = D.VSM_AM
            fig = go.Figure(go.Bar(x=v["est"], y=v["tc"], marker_color=[MAL if t > v["takt"] else AM_C for t in v["tc"]],
                                   text=[f"{t:.0f} s" for t in v["tc"]], textposition="outside"))
            fig.add_hline(y=540, line=dict(color=MAL, dash="dash", width=2), annotation_text="<b>Takt 540 s</b>")
            fig.update_yaxes(range=[0, 780], title="s")
            mostrar(estilo(fig, "6 estaciones, E5 sobre el takt", 380), "Resumen", "AM estaciones")

        def ctq():
            n = list(D.CTQ_CAP); v = [D.CTQ_CAP[k]["AM"]["cumple"] for k in n]
            fig = go.Figure(go.Bar(x=n, y=v, marker_color=MAL, text=[f"{x:.1f} %" for x in v], textposition="outside"))
            fig.add_hline(y=100, line=dict(color=BIEN, dash="dash"), annotation_text="Meta 100 %")
            fig.update_yaxes(range=[0, 115], title="% en especificación")
            mostrar(estilo(fig, "CTQ del producto en especificación", 380, "Semana 2 · N = 17"), "Resumen", "AM CTQ")
        a, b = st.columns(2)
        with a:
            seguro(tc)
        with b:
            seguro(ctq)

    elif SEC == OPC[1]:
        kgrid(kpi("Capacidad (Cpk)", f"{DM['cpk']:.2f}", "", "Media 478.80 s · a 1.2 s del nominal", ("neutro", "Casi 1.33"), BIEN),
              kpi("Scrap", "37.5", "%", "15 de 40 carritos", ("alerta", "Meta < 5 %"), NARANJA_MARCA),
              kpi("Defectos esperados", f"{DM['ppm_lp']:,.0f}", "PPM", "Nivel Z = 3.39 σ", ("ok", "−99.9 %"), BIEN),
              kpi("Lead time", "3.63", "días", "1.8 semanas para 25 buenos", ("ok", "−62.7 %"), AQUA),
              kpi("Costo unitario absorbido", f"${CD['absorbido']:,.2f}", "", "25 carritos conformes", ("ok", "−95.8 %"), MARINO))
        seccion("En vivo · Google Sheet de la semana con mejoras")
        R, HORA, err = _vivo()
        if R is None:
            st.warning(f"No pude leer el Google Sheet ahora: {err}")
        else:
            p = R["pruebas"]
            dist = 100 * p["Distancia (cm)"].between(pr.LEI_DIST, pr.LES_DIST).mean() if not p.empty else np.nan
            desv = 100 * (p["Desviación (cm)"].abs() <= pr.LIM_DESV).mean() if not p.empty else np.nan
            kgrid(kpi("Carritos probados", R["produccion"]["Probadas"], "", f"Actualizado {HORA}", None, MARINO),
                  kpi("Conformes", R["produccion"]["Conformes"], "", "CUMPLE = SÍ en E4 Pruebas", None, BIEN),
                  kpi("Distancia en spec", f"{dist:.1f}", "%", "195–205 cm", None, C_EST["E1"]),
                  kpi("Desviación en spec", f"{desv:.1f}", "%", "≤ 5 cm", None, C_EST["E2"]),
                  kpi("Scrap (en vivo)", f"{R['scrap']['pct']:.1f}", "%", "Se recalcula cada minuto", None, VINO))

            def dispersion():
                fig = go.Figure(go.Scatter(
                    x=p["Distancia (cm)"], y=p["Desviación (cm)"].abs(), mode="markers",
                    marker=dict(size=13, color=[BIEN if (195 <= a <= 205 and abs(b) <= 5) else MAL
                                                for a, b in zip(p["Distancia (cm)"], p["Desviación (cm)"])],
                                line=dict(color="white", width=2)),
                    hovertemplate="Distancia %{x} cm · desviación %{y} cm<extra></extra>"))
                fig.add_shape(type="rect", x0=195, x1=205, y0=0, y1=5, fillcolor=BIEN, opacity=.15, line_width=0)
                fig.update_xaxes(title="Distancia (cm)"); fig.update_yaxes(title="|Desviación| (cm)")
                mostrar(estilo(fig, "Cada carrito de la semana 3", 400, "Verde = cumple ambos CTQ (caja = zona objetivo)"),
                        "Resumen", "Dispersión DM")
            seguro(dispersion)

    elif SEC == OPC[2]:
        asp = secciones("res_asp", ASPECTOS)
        if asp == ASPECTOS[0]:
            cgrid(cmp("Media del ciclo", "709.93", "478.80", "s", "−231.13 s · centrado", True),
                  cmp("Cpk", "0.04", "1.27", "", "+1.23", True), cmp("Ppk", "0.04", "1.18", "", "+1.14", True),
                  cmp("PPM largo plazo", "448,453", "355", "", "−99.92 %", True),
                  cmp("Nivel sigma (LP)", "0.13 σ", "3.39 σ", "", "+3.26 σ", True),
                  cmp("Rendimiento esperado", "55.15 %", "99.96 %", "", "+44.81 pp", True))
            a, b = st.columns([1.4, 1])
            with a:
                seguro(g_campanas)
            with b:
                seguro(g_indices)
            galeria([("m_am_sixpack.png", "Antes · Capability Sixpack (semana 2)"),
                     ("c_dm_sixpack.png", "Después · Capability Sixpack (semana 3)")])
        elif asp == "Gráficas de control":
            comparar_control()
        elif asp == "WIP e inventario":
            comparar_wip()
        elif asp == "Impacto económico ($)":
            impacto_economico()
        elif asp == "CTQ del producto":
            def barras():
                n = list(D.CTQ_CAP)
                fig = go.Figure()
                for k, col, nom in (("AM", AM_C, "Antes"), ("DM", DM_C, "Después")):
                    v = [D.CTQ_CAP[c][k]["cumple"] for c in n]
                    fig.add_bar(x=n, y=v, name=nom, marker_color=col, text=[f"{x:.1f} %" for x in v], textposition="outside")
                fig.add_hline(y=100, line=dict(color=BIEN, dash="dash"), annotation_text="Meta 100 %")
                fig.update_yaxes(range=[0, 118], title="% en especificación")
                mostrar(estilo(fig, "Más carritos dentro de especificación", 400), "Resumen", "CTQ cumplimiento")

            def indices():
                n = list(D.CTQ_CAP)
                fig = go.Figure()
                for i, c in enumerate(n):
                    a_, d_ = D.CTQ_CAP[c]["AM"]["ind"], D.CTQ_CAP[c]["DM"]["ind"]
                    fig.add_scatter(x=[a_, d_], y=[c, c], mode="lines", line=dict(color="#d0d4dc", width=7),
                                    showlegend=False, hoverinfo="skip")
                fig.add_scatter(x=[D.CTQ_CAP[c]["AM"]["ind"] for c in n], y=n, mode="markers+text", name="Antes (Cnpk)",
                                text=[f"{D.CTQ_CAP[c]['AM']['ind']:.2f}" for c in n], textposition="top center",
                                marker=dict(size=17, color=AM_C, line=dict(color="white", width=2)))
                fig.add_scatter(x=[D.CTQ_CAP[c]["DM"]["ind"] for c in n], y=n, mode="markers+text", name="Después (Ppk)",
                                text=[f"{D.CTQ_CAP[c]['DM']['ind']:.2f}" for c in n], textposition="top center",
                                marker=dict(size=17, color=DM_C, line=dict(color="white", width=2)))
                fig.add_vline(x=1.33, line=dict(color=BIEN, dash="dash"), annotation_text="1.33")
                fig.update_xaxes(range=[-0.8, 1.5], title="Índice de capacidad")
                mostrar(estilo(fig, "Índice de capacidad por CTQ", 400), "Resumen", "CTQ índices")
            a, b = st.columns(2)
            with a:
                seguro(barras)
            with b:
                seguro(indices)

            def tiras():
                R, HORA, err = _vivo()
                am = pd.DataFrame(D.CORRIDAS_AM, columns=["d", "c", "Distancia", "Desv"])
                fig = make_subplots(rows=1, cols=2, subplot_titles=("Distancia (cm)", "|Desviación lateral| (cm)"))
                jit = np.random.default_rng(1)
                for col_, (v_am, lo, hi) in enumerate([(am["Distancia"], 195, 205), (am["Desv"], 0, 5)], start=1):
                    fig.add_scatter(x=0 + jit.uniform(-.15, .15, len(v_am)), y=v_am, mode="markers", name="Antes",
                                    marker=dict(color=AM_C, size=10), showlegend=col_ == 1, row=1, col=col_)
                    if R is not None and not R["pruebas"].empty:
                        v = R["pruebas"]["Distancia (cm)" if col_ == 1 else "Desviación (cm)"].abs()
                        fig.add_scatter(x=1 + jit.uniform(-.15, .15, len(v)), y=v, mode="markers", name="Después (en vivo)",
                                        marker=dict(color=DM_C, size=10), showlegend=col_ == 1, row=1, col=col_)
                    fig.add_hrect(y0=lo, y1=hi, fillcolor=BIEN, opacity=.15, line_width=0, row=1, col=col_)
                    fig.update_xaxes(tickvals=[0, 1], ticktext=["Antes", "Después"], range=[-.5, 1.5], row=1, col=col_)
                estilo(fig, "Cada corrida, antes y después", 460,
                       "Antes: 18 corridas de la semana 2 · Después: Google Sheet en vivo · franja verde = especificación")
                fig.update_layout(legend=dict(orientation="h", y=-0.12, yanchor="top", x=0.5, xanchor="center"))
                mostrar(fig, "Resumen", "Tiras CTQ")
            seguro(tiras)
        elif asp == "Fallas y retrabajos":
            cgrid(cmp("Fallas por unidad", "1.824", "1.100", "", "−39.7 %", True),
                  cmp("Corridas evaluadas", "17", "40", "", "+135 % de volumen", None),
                  cmp("Causas vitales (80 %)", "2", "6", "", "Sin causa dominante", True),
                  cmp("Tensado de hilo + Ens. 4", "23", "0", "", "Erradicadas", True))

            def pareto_uno(datos_, col, titulo):
                d = datos_[::-1]
                fig = go.Figure(go.Bar(x=[x[1] for x in d], y=[x[0] for x in d], orientation="h", marker_color=col,
                                       text=[x[1] for x in d], textposition="outside"))
                fig.update_xaxes(range=[0, 15])
                mostrar(estilo(fig, titulo, 440), "Resumen", titulo)
            c1, c2 = st.columns(2)
            with c1:
                seguro(lambda: pareto_uno(D.PARETO_AM, AM_C, "Antes · 31 retrabajos"))
            with c2:
                seguro(lambda: pareto_uno(D.PARETO_DM, DM_C, "Después · 44 fallas"))
            galeria([("c_pareto_am.png", "Pareto de retrabajo · semana 2"), ("c_pareto_dm.png", "Pareto de fallas · semana 3")])
        elif asp == "Costos":
            cgrid(cmp("Costo unitario absorbido", f"${CA['absorbido']:,.0f}", f"${CD['absorbido']:,.0f}", "",
                      f"−{100 * (1 - CD['absorbido'] / CA['absorbido']):.1f} %", True),
                  cmp("Costo del scrap", f"${CA['costo_scrap']:,.0f}", f"${CD['costo_scrap']:,.0f}", "",
                      f"−{100 * (1 - CD['costo_scrap'] / CA['costo_scrap']):.1f} %", True),
                  cmp("Precio con 30 % de utilidad", f"${CA['precio']:,.0f}", f"${CD['precio']:,.0f}", "", "Competitivo", True),
                  cmp("Costo total semanal", f"${CA['total']:,.0f}", f"${CD['total']:,.0f}", "",
                      f"+{100 * (CD['total'] / CA['total'] - 1):.1f} % (más producción)", None))

            def costos():
                cat = [("Materia prima", "mp"), ("Mano de obra", "mo"), ("Gastos indirectos", "gif")]
                fig = go.Figure()
                for k, col, nom in (("AM", AM_C, "Antes"), ("DM", DM_C, "Después")):
                    fig.add_bar(x=[c[0] for c in cat], y=[D.COSTOS[k][c[1]] for c in cat], name=nom, marker_color=col,
                                text=[f"${D.COSTOS[k][c[1]]:,.0f}" for c in cat], textposition="outside")
                fig.update_yaxes(title="MXN / semana", range=[0, 28000])
                mostrar(estilo(fig, "Costo semanal por rubro", 380), "Resumen", "Costos rubro")

            def conformes():
                fig = go.Figure()
                for k, col, nom in (("AM", AM_C, "Antes"), ("DM", DM_C, "Después")):
                    c = D.COSTOS[k]
                    fig.add_bar(x=["Conformes", "Scrap"], y=[c["conformes"], c["scrap"]], name=nom, marker_color=col,
                                text=[c["conformes"], c["scrap"]], textposition="outside")
                fig.update_yaxes(title="Carritos", range=[0, 30])
                mostrar(estilo(fig, "De 1 a 25 carritos conformes", 380), "Resumen", "Conformes")
            a, b = st.columns(2)
            with a:
                seguro(costos)
            with b:
                seguro(conformes)
        else:
            cgrid(cmp("Estaciones", "6", "4", "", "3 de ensamble + inspección", True),
                  cmp("Cuello de botella vs takt", "128 %", "67 %", "", "E5 → E3 · ya cumple el takt", True),
                  cmp("Lead time (1 carrito)", "9.73", "3.63", "días", "−62.7 %", True),
                  cmp("25 carritos buenos", "26.9", "1.8", "semanas", "−93.3 %", True),
                  cmp("Eficiencia del proceso (PCE)", "11.6 %", "9.3 %", "", "Bajó: 2.8 días de producto terminado", False),
                  cmp("Área de producción", "4.53", "3.18", "m²", "−29.8 %", True))

            def cargas():
                fig = make_subplots(rows=1, cols=2, subplot_titles=("Antes · takt 540 s", "Después · takt 720 s"),
                                    shared_yaxes=True)
                for c, v, col in ((1, D.VSM_AM, AM_C), (2, D.VSM_DM, DM_C)):
                    pct = [100 * t / v["takt"] for t in v["tc"]]
                    fig.add_bar(x=v["est"], y=pct, marker_color=[MAL if p > 100 else col for p in pct],
                                text=[f"{p:.0f} %" for p in pct], textposition="outside", showlegend=False, row=1, col=c)
                fig.add_hline(y=100, line=dict(color=MAL, dash="dash", width=2))
                fig.update_yaxes(title="% del takt", range=[0, 150], row=1, col=1)
                mostrar(estilo(fig, "Carga de cada estación respecto al takt", 400), "Resumen", "Cargas")
            seguro(cargas)
            nota("Antes: jornada de 45 min y takt 540 s · Después: jornada de 1 h y takt 720 s.")
            galeria([("c_layout_am.png", "Layout antes · 4.5291 m²"), ("c_layout_dm.png", "Layout después · 3.1788 m²")])

    else:
        caidas = 8  # «Caída o deslizamiento de componentes» en Observaciones (semana 3)
        R, _, _ = _vivo()
        if R is not None:
            pd_ = R["pareto_defectos"].set_index("Tipo de defecto")["Frecuencia"]
            caidas = int(pd_.get("Caída o deslizamiento de componentes", caidas))
        tabla_ctq = [tuple(c.format(caidas=caidas, cambio=f"−{100 * (1 - caidas / 23):.0f} %") for c in r) for r in CTQ_TABLA]
        n = {k: sum(1 for r in tabla_ctq if r[5] == k) for k in CLASE}
        kgrid(kpi("Cumplen", n["ok"], f"de {len(CTQ_TABLA)}", "", ("ok", "En meta"), BIEN),
              kpi("Mejoraron", n["mej"], "", "Aún fuera de meta", ("neutro", "En camino"), AMBAR_MARCA),
              kpi("No cumplen", n["mal"], "", "Sin retroceso en ningún CTQ", None, MAL))
        filas = "".join(
            f"<tr><td><b>{e(c)}</b></td><td>{e(m)}</td><td class='am'>{e(a)}</td><td class='dm'>{e(d)}</td>"
            f"<td><b>{e(ch)}</b></td><td><span class='badge {CLASE[cl]}'>{e(t)}</span></td></tr>"
            for c, m, a, d, ch, cl, t in tabla_ctq)
        st.markdown(_plano(f"""<style>.tctq {{width:100%;border-collapse:separate;border-spacing:0;background:white;
            border:1px solid #e3e7ef;border-radius:16px;overflow:hidden;font-size:.95rem}}
            .tctq th {{background:{MARINO};color:white;text-align:left;padding:12px;font-family:Montserrat}}
            .tctq td {{padding:11px 12px;border-top:1px solid #eef1f5;vertical-align:middle}}
            .tctq td.am {{color:#6b7482}} .tctq td.dm {{color:{MARINO};font-weight:600}}
            .tctq tr:hover td {{background:#f7f9fc}}</style>
            <table class="tctq"><tr><th>CTQ</th><th>Meta</th><th>Antes (AM)</th><th>Después (DM)</th><th>Cambio</th>
            <th>Estado</th></tr>{filas}</table>"""), unsafe_allow_html=True)

        def semaforo():
            orden = ["ok", "mej", "mal", "na"]; nom = {"ok": "Cumple", "mej": "Mejoró", "mal": "No cumple", "na": "Sin dato"}
            col = {"ok": BIEN, "mej": AMBAR_MARCA, "mal": MAL, "na": GRIS}
            fig = go.Figure()
            for k in [o for o in orden if n[o]]:
                fig.add_bar(x=[n[k]], y=["CTQ"], orientation="h", name=nom[k], marker_color=col[k], text=[f"{nom[k]} · {n[k]}"],
                            textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=15))
            fig.update_layout(barmode="stack", showlegend=False, bargap=.1)
            fig.update_xaxes(visible=False); fig.update_yaxes(visible=False)
            mostrar(estilo(fig, None, 120), "Resumen", "Semáforo CTQ")
        seguro(semaforo)
        nota("Antes: semana 2 (6 estaciones, takt 540 s). Después: semana 3 con mejoras (3 + 1 estaciones). "
             "Productividad antes = 17 carritos en 5 jornadas de 45 min; después = 40 carritos en 5 jornadas de 1 h. "
             "Seguridad estructural después: caídas o deslizamientos de componentes registrados en las Observaciones del Google Sheet.")


def comparar_control():
    et_a, v_a = spc.serie_am()
    et_d, v_d, hora, err = spc.serie_dm()
    if err or not v_d:
        st.warning(f"No pude leer el Google Sheet ahora: {err}")
        return
    a, d = spc.imr(v_a), spc.imr(v_d)
    fa, fd = int(a["fuera"].sum()), int(d["fuera"].sum())
    cgrid(cmp("Media del ciclo", f"{a['media']:.1f}", f"{d['media']:.1f}", "s", f"{d['media'] - a['media']:+.1f} s", True),
          cmp("σ corto plazo (MR̄/d2)", f"{a['s']:.1f}", f"{d['s']:.1f}", "s",
              f"{100 * (d['s'] / a['s'] - 1):+.1f} %", d["s"] < a["s"]),
          cmp("Ancho de los límites", f"{a['lcs'] - a['lci']:.0f}", f"{d['lcs'] - d['lci']:.0f}", "s",
              "Proceso más predecible" if d["lcs"] - d["lci"] < a["lcs"] - a["lci"] else "", True),
          cmp("LCS del ciclo vs LES 720 s", f"{a['lcs']:.0f}", f"{d['lcs']:.0f}", "s",
              "Ya cabe dentro de la especificación" if d["lcs"] <= 720 else "Aún rebasa la LES", d["lcs"] <= 720),
          cmp("Puntos fuera de control", fa, fd, "", "Ambos estables" if fa == fd == 0 else "", None))

    def lado_a_lado():
        c1, c2 = st.columns(2)
        for c, (et, v, col, tit, sub) in zip((c1, c2), (
                (et_a, v_a, AM_C, "Antes · semana 2", "E5 · 14 carros"),
                (et_d, v_d, DM_C, "Después · semana 3", f"E3 · {len(v_d)} carros · en vivo ({hora})"))):
            fig, _ = spc.figura(et, v, col, (240, 720), yrango=[150, 1050], alto=540)
            estilo(fig, tit, 540, sub)
            fig.update_layout(showlegend=False, margin=dict(r=120))
            with c:
                mostrar(fig, "Resumen", f"Control {tit}")
    seguro(lado_a_lado)

    def medias():
        fig = go.Figure()
        fig.add_scatter(x=list(range(1, len(v_a) + 1)), y=v_a, mode="lines+markers", name="Antes (E5)",
                        line=dict(color=AM_C, width=2))
        fig.add_scatter(x=list(range(1, len(v_d) + 1)), y=v_d, mode="lines+markers", name="Después (E3)",
                        line=dict(color=DM_C, width=2))
        for y, t, c in ((720, "LES 720", MAL), (240, "LEI 240", MAL)):
            fig.add_hline(y=y, line=dict(color=c, dash="dot"), annotation_text=t, annotation_font_color=c)
        fig.update_xaxes(title="Carro (orden de producción)"); fig.update_yaxes(title="Tiempo de ciclo (s)")
        mostrar(estilo(fig, "Las dos semanas en la misma escala", 380, "Misma escala y límites de especificación"),
                "Resumen", "Control superpuesto")
    seguro(medias)
    nota("Cartas I-MR calculadas en Python (d2 = 1.128, D4 = 3.267). Tiempo de ciclo = estación cuello de botella de cada "
         "semana: E5 en la semana 2 y E3 en la semana 3. En rojo, puntos fuera de ±3σ o rachas de 9 del mismo lado.")


def comparar_wip():
    am = sum(v for _, v in D.WIP_AM); dm = sum(v for _, v in D.WIP_DM)
    di = D.DIAS_INV
    cgrid(cmp("Piezas en proceso (WIP en línea)", am, dm, "pz", f"−{100 * (1 - dm / am):.1f} %", True),
          cmp("Días de inventario en línea", di["En línea (entre estaciones)"][0], di["En línea (entre estaciones)"][1],
              "días", "Supermercados kanban + FIFO", True),
          cmp("Materia prima en almacén", di["Almacén de materia prima"][0], di["Almacén de materia prima"][1], "días",
              "1 entrega de kits por día", True),
          cmp("Producto terminado en almacén", "1 carrito", "14 carritos", "", "2.8 días: la mayor parte del lead time", False))

    def barras_wip():
        fig = make_subplots(rows=1, cols=2, subplot_titles=(f"Antes · {am} piezas", f"Después · {dm} piezas"),
                            shared_yaxes=True, column_widths=[.6, .4])
        fig.add_bar(x=[x[0] for x in D.WIP_AM], y=[x[1] for x in D.WIP_AM], marker_color=AM_C,
                    text=[x[1] for x in D.WIP_AM], textposition="outside", showlegend=False, row=1, col=1)
        fig.add_bar(x=[x[0].split(" (")[0] for x in D.WIP_DM], y=[x[1] for x in D.WIP_DM], marker_color=DM_C,
                    text=[x[1] for x in D.WIP_DM], textposition="outside", showlegend=False, row=1, col=2,
                    hovertext=[x[0] for x in D.WIP_DM], hoverinfo="text+y")
        fig.update_yaxes(title="Piezas", range=[0, 160], row=1, col=1)
        mostrar(estilo(fig, "Piezas en proceso entre estaciones", 420, "Triángulos de inventario del VSM"),
                "Resumen", "WIP piezas")

    def dias():
        fig = go.Figure()
        cols = [GRIS, NARANJA_MARCA, VINO]
        for (k, (a, d_)), c in zip(di.items(), cols):
            fig.add_bar(x=["Antes", "Después"], y=[a, d_], name=k, marker_color=c,
                        text=[f"{a:g}" if a else "", f"{d_:g}" if d_ else ""], textposition="inside")
        fig.update_layout(barmode="stack", bargap=.45)
        fig.update_yaxes(title="Días de inventario")
        mostrar(estilo(fig, "Dónde se acumulan los días", 420, "Antes: 8.4 días · Después: 3.2 días"), "Resumen", "WIP días")
    c1, c2 = st.columns([1.4, 1])
    with c1:
        seguro(barras_wip)
    with c2:
        seguro(dias)

    def vivo():
        BYTES, HORA, _, err = datos.obtener_bytes()
        if err:
            return
        _, R, _ = datos.procesar(BYTES, pr.TAKT_S, pr.DIST_TRANSPORTE_CM, pr.JORNADA_PLAN_S, ())
        w = R["wip_dia"]
        fig = go.Figure(go.Bar(x=[f"Día {d_}" for d_ in w.index], y=w.values, marker_color=DM_C, text=w.values,
                               textposition="outside"))
        fig.update_yaxes(title="Piezas", range=[0, max(w.max(), 1) * 1.4])
        mostrar(estilo(fig, "WIP al cierre de cada jornada · semana 3 (en vivo)", 320,
                       f"Observaciones «WIP:» del Google Sheet · {HORA}"), "Resumen", "WIP vivo")
    seguro(vivo)
    nota("El WIP en línea casi desaparece (de 184 a 4 piezas). De los 3.63 días de lead time de la semana 3, 2.8 son los "
         "14 carritos que esperan en el almacén de producto terminado, no inventario dentro de la línea.")


def impacto_economico():
    """Traduce los indicadores AM vs DM a pesos (MXN). Fuente: 6.4 Costos AM vs DM."""
    a, d = CA, CD
    precio = d["precio"]                       # mismo precio de mercado para ambas semanas
    res_a = a["conformes"] * precio - a["total"]
    res_d = d["conformes"] * precio - d["total"]
    nc_a = 100 * a["scrap"] / (a["scrap"] + a["conformes"]) * a["unitario"]
    nc_d = 100 * d["scrap"] / (d["scrap"] + d["conformes"]) * d["unitario"]
    m = lambda v: f"${v:,.0f}" if v >= 0 else f"−${abs(v):,.0f}"

    kgrid(kpi("Resultado semanal", m(res_d), "", f"Antes: {m(res_a)} (pérdida)", ("ok", f"+{m(res_d - res_a)}"), BIEN),
          kpi("Ahorro en scrap", m(a["costo_scrap"] - d["costo_scrap"]), "/ semana",
              f"{m(a['costo_scrap'])} → {m(d['costo_scrap'])}", ("ok", "−58.5 %"), AQUA),
          kpi("Ahorro por carrito conforme", m(a["absorbido"] - d["absorbido"]), "",
              f"{m(a['absorbido'])} → {m(d['absorbido'])}", ("ok", "−95.8 %"), MARINO),
          kpi("Pedido de 25 carritos OK", m(25 * a["absorbido"] - d["total"]), "ahorro",
              f"{m(25 * a['absorbido'])} → {m(d['total'])}", ("ok", "26.9 → 1.8 semanas"), NARANJA_MARCA))

    def cascada():
        fig = go.Figure(go.Waterfall(
            x=["Antes<br>(semana 2)", "+24 carritos<br>conformes", "Mayor costo<br>semanal", "Después<br>(semana 3)"],
            measure=["absolute", "relative", "relative", "total"],
            y=[res_a, (d["conformes"] - a["conformes"]) * precio, -(d["total"] - a["total"]), 0],
            text=[m(res_a), "+" + m((d["conformes"] - a["conformes"]) * precio), m(-(d["total"] - a["total"])), m(res_d)],
            textposition="outside", cliponaxis=False, connector=dict(line=dict(color="#c8ced8", width=1)),
            increasing=dict(marker=dict(color=BIEN)), decreasing=dict(marker=dict(color=MAL)),
            totals=dict(marker=dict(color=DM_C))))
        fig.add_hline(y=0, line=dict(color=TINTA2, width=1))
        fig.update_yaxes(title="MXN por semana", range=[res_a * 1.3, max(res_d, res_a + (d["conformes"] - a["conformes"]) * precio) * 1.9])
        fig.update_xaxes(tickangle=0)
        mostrar(estilo(fig, "De pérdida a ganancia", 440, f"Ambas semanas al mismo precio de venta: {m(precio)} por carrito conforme"),
                "Resumen", "Cascada económica")

    def por_conforme():
        rubros = [("Materia prima", "mp", NARANJA_MARCA), ("Mano de obra", "mo", MARINO), ("Gastos indirectos", "gif", AMBAR_MARCA)]
        fig = go.Figure()
        for nom, k, col in rubros:
            v = [a[k] / a["conformes"], d[k] / d["conformes"]]
            fig.add_bar(x=["Antes", "Después"], y=v, name=nom, marker_color=col, text=[m(x) for x in v],
                        textposition="inside", insidetextanchor="middle")
        fig.update_layout(barmode="stack", bargap=.45)
        for x_, v_ in (("Antes", a["absorbido"]), ("Después", d["absorbido"])):
            fig.add_annotation(x=x_, y=v_, text=f"<b>{m(v_)}</b>", showarrow=False, yshift=14)
        fig.update_yaxes(title="MXN por carrito conforme", range=[0, a["absorbido"] * 1.12])
        mostrar(estilo(fig, "Lo que cuesta cada carrito bueno", 440, f"{m(a['absorbido'])} → {m(d['absorbido'])}"),
                "Resumen", "Costo por conforme")
    c1, c2 = st.columns([1.3, 1])
    with c1:
        seguro(cascada)
    with c2:
        seguro(por_conforme)

    seccion("Cada indicador, en pesos")
    filas = [
        ("Scrap", "94.44 % → 37.5 %", m(a["costo_scrap"]), m(d["costo_scrap"]), m(a["costo_scrap"] - d["costo_scrap"]) + " / semana", True),
        ("Carritos conformes", "1 → 25", m(res_a), m(res_d), f"+{m(res_d - res_a)} / semana (resultado)", True),
        ("Costo de no calidad", "por cada 100 carritos producidos", m(nc_a), m(nc_d), m(nc_a - nc_d) + " menos", True),
        ("Costo unitario (todo lo producido)", "18 → 40 carritos", m(a["unitario"]), m(d["unitario"]),
         m(a["unitario"] - d["unitario"]) + " por carrito", True),
        ("Mano de obra por carrito conforme", "misma nómina, 25× más carritos buenos", m(a["mo"] / a["conformes"]),
         m(d["mo"] / d["conformes"]), m(a["mo"] / a["conformes"] - d["mo"] / d["conformes"]) + " por carrito", True),
        ("Materia prima por carrito conforme", "menos material desperdiciado", m(a["mp"] / a["conformes"]),
         m(d["mp"] / d["conformes"]), m(a["mp"] / a["conformes"] - d["mp"] / d["conformes"]) + " por carrito", True),
        ("Precio de venta con 30 % de utilidad", "lo que tendría que cobrarse", m(a["precio"]), m(d["precio"]),
         "Competitivo", True),
        ("Producto terminado en almacén", "1 → 14 carritos (2.8 días)", m(1 * a["unitario"]), m(14 * d["unitario"]),
         "Capital inmovilizado: +" + m(14 * d["unitario"] - a["unitario"]), False),
        ("Costo total semanal", "más carritos producidos", m(a["total"]), m(d["total"]), "+" + m(d["total"] - a["total"]) + " / semana",
         False),
    ]
    html = "".join(
        f"<tr><td><b>{e(n)}</b><br><span style='color:{TINTA2};font-size:.82rem'>{e(dt)}</span></td>"
        f"<td class='am'>{e(x)}</td><td class='dm'>{e(y)}</td>"
        f"<td><span class='badge {'b-ok' if ok else 'b-mal'}'>{'Ganancia' if ok else 'Costo'}</span> {e(z)}</td></tr>"
        for n, dt, x, y, z, ok in filas)
    st.markdown(_plano(f"""<style>.tmx {{width:100%;border-collapse:separate;border-spacing:0;background:white;
        border:1px solid #e3e7ef;border-radius:16px;overflow:hidden;font-size:.95rem}}
        .tmx th {{background:{MARINO};color:white;text-align:left;padding:12px;font-family:Montserrat}}
        .tmx td {{padding:10px 12px;border-top:1px solid #eef1f5;vertical-align:middle}}
        .tmx td.am {{color:#6b7482;font-family:Montserrat;font-weight:700}}
        .tmx td.dm {{color:{MARINO};font-family:Montserrat;font-weight:800}}</style>
        <table class="tmx"><tr><th>Indicador</th><th>Antes (AM)</th><th>Después (DM)</th><th>Impacto</th></tr>{html}</table>"""),
                unsafe_allow_html=True)
    nota(f"Cifras de «6.4 Costos AM vs DM». Para comparar ganancia o pérdida, ambas semanas se valúan al mismo precio de "
         f"venta ({m(precio)}, el precio con 30 % de utilidad de la semana 3). Costo de no calidad = % de scrap × costo "
         f"unitario de producción.")
