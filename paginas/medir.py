"""FASE 2 · MEDIR — sistema de medición, línea base del tiempo de ciclo, CTQ y métricas Lean (semana 2, antes de la mejora)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from paginas import datos_fases as D
from ui import (AMBAR_MARCA, AQUA, BIEN, C_EST, GRIS, MAL, MARINO, NARANJA_MARCA, RAIZ, TINTA2, VINO, chips, estilo,
                galeria, imagen, kgrid, kpi, mini_hero, mostrar, nota, seccion, secciones, seguro, tabla)

OPC = ["Línea base", "Sistema de medición", "CTQ antes de la mejora", "Métricas Lean y VSM"]


def curva_normal(fig, media, sd, nombre, color, lei=None, les=None, relleno=True):
    x = np.linspace(media - 4 * sd, media + 4 * sd, 300)
    y = np.exp(-0.5 * ((x - media) / sd) ** 2) / (sd * np.sqrt(2 * np.pi))
    fig.add_trace(go.Scatter(x=x, y=y, name=nombre, mode="lines", line=dict(color=color, width=3),
                             fill="tozeroy" if relleno else None, opacity=.85,
                             hovertemplate=f"{nombre}<br>%{{x:.0f}}<extra></extra>"))
    return fig


def specs(fig, lei, les, nominal=None):
    for v, t in ((lei, "LEI"), (les, "LES")):
        if v is not None:
            fig.add_vline(x=v, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"<b>{t} {v:g}</b>",
                          annotation_font_color=MAL, annotation_bgcolor="rgba(255,255,255,.85)")
    if nominal is not None:
        fig.add_vline(x=nominal, line=dict(color=BIEN, dash="dot", width=2), annotation_text=f"Nominal {nominal:g}",
                      annotation_position="bottom right", annotation_font_color=BIEN)


def render():
    mini_hero("Fase 2 · Medir", "¿Medimos bien? ¿Cómo estaba el proceso?",
              "Sistemas de medición validados y línea base de la semana 2 (antes de la mejora).")
    SEC = secciones("medir", OPC)
    am = D.TC["AM"]

    if SEC == OPC[0]:
        kgrid(kpi("Tiempo de ciclo medio", f"{am['media']:.2f}", "s", "LES 720 s · a 10.07 s del límite",
                  ("alerta", "Descentrado"), MAL),
              kpi("Cpk / Ppk", f"{am['cpk']:.2f} / {am['ppk']:.2f}", "", f"Cp {am['cp']} · Pp {am['pp']}",
                  ("alerta", "Meta ≥ 1.33"), VINO),
              kpi("PPM largo plazo", f"{am['ppm_lp']:,.0f}", "", f"Nivel Z = {am['z_lp']} σ", ("alerta", "Meta 3.4 PPM"),
                  NARANJA_MARCA),
              kpi("Estabilidad", "St = 0 %", "", "0 puntos fuera de ±3σ (I-MR)", ("ok", "Estable"), BIEN),
              kpi("Normalidad", f"p = {am['ad_p']}", "", "Anderson-Darling · N = 14", ("ok", "Normal"), AQUA))

        def campana():
            fig = curva_normal(go.Figure(), am["media"], am["s_lp"], "Semana 2", MAL)
            specs(fig, D.LEI_TC, D.LES_TC, D.NOM_TC)
            fig.add_vrect(x0=D.LES_TC, x1=am["media"] + 4 * am["s_lp"], fillcolor=MAL, opacity=.08, line_width=0,
                          annotation_text="<b>44.85 % fuera</b>", annotation_position="bottom right", annotation_font_color=MAL)
            fig.update_xaxes(title="Tiempo de ciclo (s)"); fig.update_yaxes(title="Densidad", showticklabels=False)
            mostrar(estilo(fig, "La mitad de la campana rebasa el LES", 380,
                           "Distribución normal ajustada (μ = 709.93 s, σ = 77.73 s) contra la especificación 240–720 s"),
                    "Medir", "Línea base")
        seguro(campana)
        st.markdown(chips(["Problema crónico de nivel, no de causas especiales", "Mejora: centrar y reducir el ciclo"], "💡"),
                    unsafe_allow_html=True)
        seccion("Gráficas de Minitab · semana 2")
        galeria([("m_lb_carta_i.png", "Carta I del tiempo de ciclo (N = 14)"),
                 ("m_lb_hist.png", "Histograma y ajuste normal"),
                 ("m_am_prob.png", "Probabilidad normal (AD = 0.380; p = 0.354)"),
                 ("m_am_sixpack.png", "Capability Sixpack (LEI 240 · LES 720)")])

    elif SEC == OPC[1]:
        kgrid(*[kpi(n.split(" (")[0], f"{ve:.2f} %", "%VE", f"ndc {ndc} · operadores {po}", ("ok", v), c)
                for (n, ve, tol, ndc, po, v), c in zip(D.GAGE, [MARINO, AQUA, NARANJA_MARCA, AMBAR_MARCA])])

        def barras_gage():
            nombres = [g[0] for g in D.GAGE]
            fig = go.Figure()
            fig.add_bar(x=nombres, y=[g[1] for g in D.GAGE], name="% Variación del estudio", marker_color=MARINO,
                        text=[f"{g[1]:.2f} %" for g in D.GAGE], textposition="outside")
            fig.add_bar(x=nombres, y=[g[2] or 0 for g in D.GAGE], name="% Tolerancia", marker_color=NARANJA_MARCA,
                        text=[f"{g[2]:.2f} %" if g[2] is not None else "n/a" for g in D.GAGE], textposition="outside")
            for y, t, c in ((10, "Aceptable < 10 %", BIEN), (30, "Inaceptable > 30 %", MAL)):
                fig.add_hline(y=y, line=dict(color=c, dash="dash"), annotation_text=t, annotation_font_color=c,
                              annotation_position="top left")
            fig.update_yaxes(range=[0, 35], title="%")
            mostrar(estilo(fig, "Los 4 sistemas de medición son aceptables", 400, "%GRR por instrumento (Minitab, ANOVA)"),
                    "Medir", "Gage")
        seguro(barras_gage)

        def flex_antes_despues():
            fig = go.Figure(go.Bar(x=["1.er estudio", "2.º estudio (corregido)"], y=[D.FLEX_PRIMER_ESTUDIO, 3.29],
                                   marker_color=[MAL, BIEN], text=["31.16 %", "3.29 %"], textposition="outside"))
            fig.add_hline(y=30, line=dict(color=MAL, dash="dash"), annotation_text="Límite 30 %")
            fig.update_yaxes(range=[0, 38], title="P/T (%)")
            mostrar(estilo(fig, "Flexómetro: acción correctiva", 330, "Operador reemplazado y método estandarizado"),
                    "Medir", "Flexómetro")
        a, b = st.columns([1, 1.4])
        with a:
            seguro(flex_antes_despues)
        with b:
            seccion("Plan de calibración")
            tabla(pd.DataFrame(D.CALIBRACION, columns=["Instrumento", "Patrón", "Calibración", "Verificación", "Criterio"]),
                  "Medir", "Calibración")
            nota("Sin certificados trazables: la confiabilidad se sustenta en verificaciones y en los estudios Gage R&R.")
        seccion("Informes de Minitab")
        galeria([("m_gage_bascula.png", "Báscula · peso"), ("m_gage_flex.png", "Flexómetro · distancia"),
                 ("m_gage_video.png", "Video · tiempos"), ("m_gage_crono.png", "Cronómetro · tiempo de recorrido")])

    elif SEC == OPC[2]:
        var = secciones("medir_ctq", list(D.CTQ_CAP))
        c = D.CTQ_CAP[var]; a = c["AM"]
        kgrid(kpi("Cumplen especificación", f"{a['cumple']:.1f} %", "", f"N = {a['n']} corridas", ("alerta", "Incapaz"), MAL),
              kpi("Mediana / media", f"{a['mediana']} / {a['media']}", c["unidad"], f"Desv. est. {a['s']}", None, MARINO),
              kpi(a["idx"], f"{a['ind']:.2f}", "", "Método empírico de percentiles", ("alerta", "Meta ≥ 1.33"), VINO),
              kpi("PPM observadas", f"{a['ppm']:,.0f}", "", a["dist"], None, NARANJA_MARCA))

        def puntos():
            df = pd.DataFrame(D.CORRIDAS_AM, columns=["Día", "Ciclo", "Distancia", "Desviación lateral"])
            df["Corrida"] = [f"D{d}·C{c_}" for d, c_ in zip(df["Día"], df["Ciclo"])]
            if var == "Tiempo de recorrido":
                st.info("El tiempo de recorrido de la semana 2 se resume con el informe de Minitab de abajo.")
                return
            y = df[var if var in df else "Distancia"]
            ok = y.between(c["lei"] if c["lei"] is not None else -1e9, c["les"])
            fig = go.Figure(go.Scatter(x=df["Corrida"], y=y, mode="markers+lines", line=dict(color=GRIS, width=1),
                                       marker=dict(size=13, color=[BIEN if o else MAL for o in ok],
                                                   line=dict(color="white", width=2)),
                                       hovertemplate="%{x}: %{y} " + c["unidad"] + "<extra></extra>"))
            if c["lei"] is not None:
                fig.add_hrect(y0=c["lei"], y1=c["les"], fillcolor=BIEN, opacity=.12, line_width=0,
                              annotation_text="Zona de especificación", annotation_position="top left")
            else:
                fig.add_hrect(y0=0, y1=c["les"], fillcolor=BIEN, opacity=.12, line_width=0,
                              annotation_text="≤ 5 cm", annotation_position="top left")
            fig.update_yaxes(title=f"{var} ({c['unidad']})")
            mostrar(estilo(fig, f"{var}: {int((~ok).sum())} de {len(ok)} corridas fuera", 400,
                           "Corridas registradas en la rampa · semana 2 (verde = dentro, rojo = fuera)"), "Medir", var)
        seguro(puntos)
        img = {"Distancia": "m_ctq_dist.png", "Desviación lateral": "m_ctq_desv.png", "Tiempo de recorrido": "m_ctq_tiempo.png"}
        seccion("Informe de capacidad · Minitab")
        a_, _ = st.columns([1.3, 1])
        with a_:
            imagen(RAIZ / "assets" / img[var], f"{var} · semana 2 · método empírico de percentiles")

    else:
        v = D.VSM_AM
        kgrid(kpi("Takt time", f"{v['takt']}", "s", "Jornada 45 min · 5 carritos/día", None, MARINO),
              kpi("Cuello de botella", "E5", "", "691.86 s = 128 % del takt", ("alerta", "No cumple takt"), MAL),
              kpi("Lead time (1 carrito)", f"{v['lead_dias']}", "días", f"TVA {v['tva']:,.2f} s · PCE {v['pce']} %",
                  None, NARANJA_MARCA),
              kpi("Carritos buenos", f"{v['buenos_dia']}", "/ día", "1 de cada 17 cumple", ("alerta", "Meta 5 / día"), VINO),
              kpi("25 carritos buenos", f"{v['lt25_sem']}", "semanas", "Al ritmo de 794 s / carrito", None, AMBAR_MARCA))

        def carga():
            colores = [MAL if t > v["takt"] else MARINO for t in v["tc"]]
            fig = go.Figure(go.Bar(x=v["est"], y=v["tc"], marker_color=colores, text=[f"{t:.0f} s" for t in v["tc"]],
                                   textposition="outside", hovertemplate="%{x}: %{y:.2f} s<extra></extra>"))
            fig.add_hline(y=v["takt"], line=dict(color=MAL, dash="dash", width=2), annotation_text="<b>Takt 540 s</b>",
                          annotation_font_color=MAL)
            fig.update_yaxes(title="Tiempo de ciclo (s)", range=[0, 780])
            mostrar(estilo(fig, "E5 rebasa el takt: es el cuello de botella", 380, "Tiempo de ciclo por estación · semana 2"),
                    "Medir", "Carga AM")

        def scrap():
            fig = go.Figure(go.Bar(x=v["est"], y=v["scrap"], marker_color=[MAL if s > 5 else AQUA for s in v["scrap"]],
                                   text=[f"{s:.1f} %" for s in v["scrap"]], textposition="outside"))
            fig.add_hline(y=5, line=dict(color=MAL, dash="dash"), annotation_text="Meta < 5 %")
            fig.update_yaxes(title="Scrap (%)", range=[0, 110])
            mostrar(estilo(fig, "El scrap se concentra en E6", 380, "Scrap por estación · semana 2"), "Medir", "Scrap AM")
        a_, b_ = st.columns(2)
        with a_:
            seguro(carga)
        with b_:
            seguro(scrap)
        seccion("VSM actual · antes de la mejora")
        imagen(RAIZ / "assets" / "v_vsm_am.png", "VSM semana 2 · takt 540 s")
