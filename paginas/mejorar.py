"""FASE 4 · MEJORAR — DOE, validación, balanceo, VSM, empaque y resultados de la semana con mejoras (en vivo)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import pag_post
from paginas import datos_fases as D
from ui import (AMBAR_MARCA, AQUA, BIEN, C_EST, GRIS, MAL, MARINO, NARANJA_MARCA, RAIZ, TINTA2, VINO, cgrid, chips, cmp,
                estilo, galeria, imagen, kgrid, kpi, mini_hero, mostrar, nota, seccion, secciones, seguro)

OPC_DISENO = ["Diseño de experimentos", "Validación (DCA)", "Balanceo de línea", "VSM y layout", "Empaque"]
OPC = OPC_DISENO + [o for o in pag_post.OPC if o != "Datos"]  # orden lógico: diseñar → validar → implementar → resultados de la semana


def render():
    mini_hero("Fase 4 · Mejorar", "Lo que cambiamos y lo que logramos",
              "Del diseño de experimentos a la semana con mejoras, en vivo desde Google Sheets.")
    sub = secciones("mejorar", OPC)
    if sub in pag_post.OPC:
        pag_post.render(sub)
        return

    if sub == OPC_DISENO[0]:
        kgrid(kpi("Diseño", "2⁵⁻¹", "", "16 corridas · resolución V", None, MARINO),
              kpi("Factores", 5, "X vitales", "Grosor, cinta, longitud, holgura, popote", None, NARANJA_MARCA),
              kpi("Respuestas", 3, "Y", "Transformación de Johnson (normalidad)", ("ok", "Supuestos OK"), AQUA),
              kpi("Deseabilidad", "0.52", "", "Compromiso entre Y1, Y2 y Y3", None, AMBAR_MARCA))
        resp = secciones("doe_y", list(D.DOE_F))

        def efectos():
            t = sorted(D.DOE_F[resp], key=lambda r: r[1])
            fig = go.Figure(go.Bar(
                x=[r[1] for r in t], y=[r[0] for r in t], orientation="h",
                marker_color=[NARANJA_MARCA if "×" in r[0] else MARINO for r in t],
                text=[f"F = {r[1]:,.1f} · p = {r[2]:.3f}" for r in t], textposition="outside",
                hovertemplate="%{y}<br>F = %{x:,.2f}<extra></extra>"))
            fig.update_xaxes(type="log", title="Valor F (escala log)", range=[0.5, np.log10(max(r[1] for r in t)) + 1.1])
            mostrar(estilo(fig, f"Efectos significativos sobre {resp}", 140 + 38 * len(t),
                           "Azul = efecto principal · Naranja = interacción (todos p < 0.05)"), "Mejorar", f"DOE {resp}")
        seguro(efectos)
        seccion("Configuración óptima")
        st.markdown(chips([f"{a}: {b}" for a, b in D.OPTIMO], "💡"), unsafe_allow_html=True)
        y = resp[:2].lower()
        galeria([(f"p_doe_anova_{y}.png", f"ANOVA · {resp}"), (f"p_doe_resid_{y}.png", "Residuos (Johnson)"),
                 (f"p_doe_johnson_{y}.png", "Transformación de Johnson"), ("p_optimizador.png", "Optimizador de respuestas")])

    elif sub == OPC_DISENO[1]:
        def medias(datos, titulo, sub_, color):
            fig = go.Figure()
            for niv, n, m, s in datos:
                ic = 2.024 * s / np.sqrt(n)
                fig.add_scatter(x=[niv], y=[m], mode="markers", marker=dict(size=18, color=color),
                                error_y=dict(type="data", array=[ic], thickness=3, width=10, color=color), showlegend=False,
                                hovertemplate=f"{niv}<br>media {m:.2f} cm · IC95 ± {ic:.2f}<extra></extra>")
            fig.add_hrect(y0=195, y1=205, fillcolor=BIEN, opacity=.12, line_width=0, annotation_text="200 ± 5 cm",
                          annotation_position="top left")
            fig.update_yaxes(title="Distancia (cm)", range=[183, 215])
            mostrar(estilo(fig, titulo, 360, sub_), "Mejorar", titulo)
        a, b = st.columns(2)
        with a:
            seguro(lambda: medias(D.DCA_PISTA, "Papel en pista", "F = 600.07 · p < 0.001 · R² = 94.0 %", MARINO))
        with b:
            seguro(lambda: medias(D.DCA_HILO, "Tipo de hilo", "F = 487.11 · p < 0.001 · R² = 96.3 %", NARANJA_MARCA))
        st.markdown(chips(["Sin papel: 200.1 cm (centrado)", "Tipo 1 de hilo: 200.3 cm", "Tukey: todos los grupos difieren"],
                          "💡"), unsafe_allow_html=True)
        galeria([("p_dca_pista_caja.png", "Caja · papel en pista"), ("p_dca_hilo_caja.png", "Caja · tipo de hilo"),
                 ("p_dca_pista_tukey.png", "Tukey · pista"), ("p_dca_hilo_tukey.png", "Tukey · tipo de hilo"),
                 ("p_dca_pista_resid.png", "Residuos · pista"), ("p_dca_hilo_valores.png", "Valores individuales · hilo")])

    elif sub == OPC_DISENO[2]:
        cual = secciones("bal", ["Implementado (semana 3)", "Propuesto (3 estaciones · C = 452 s)"])
        datos, lim = (D.BALANCEO_SEM3, 360) if cual.startswith("Impl") else (D.BALANCEO_PROP, 452)

        def apilado():
            fig = go.Figure()
            pal = ["#0f4a96", "#1b64be", "#338ced", "#6aabf1", "#9dc8f7", "#f47230", "#f8b020"]
            cuenta = {}
            for et, est, t in datos:
                i = cuenta.get(est, 0); cuenta[est] = i + 1
                fig.add_bar(x=[est], y=[t], name=et, marker_color=pal[i % len(pal)], text=et if t > 35 else "",
                            textposition="inside", insidetextanchor="middle", showlegend=False,
                            hovertemplate=f"{est} · {et}: {t:.2f} s<extra></extra>")
            tot = pd.DataFrame(datos, columns=["e", "est", "t"]).groupby("est")["t"].sum()
            for est, v in tot.items():
                fig.add_annotation(x=est, y=v, text=f"<b>{v:.0f} s</b>", showarrow=False, yshift=12)
            fig.add_hline(y=lim, line=dict(color=NARANJA_MARCA, dash="dot", width=2),
                          annotation_text=f"<b>Ciclo objetivo del balanceo {lim} s</b>", annotation_font_color=NARANJA_MARCA,
                          annotation_position="top right", annotation_yshift=18)
            fig.add_hline(y=720, line=dict(color=MAL, dash="dash", width=2), annotation_text="<b>Takt 720 s</b>",
                          annotation_font_color=MAL)
            fig.update_layout(barmode="stack", bargap=0.45)
            fig.update_yaxes(title="Segundos", range=[0, 800])
            mostrar(estilo(fig, "Carga por estación", 440, "Cada bloque es un elemento de trabajo (pasa el cursor)"),
                    "Mejorar", "Balanceo")
        a, b = st.columns([1.5, 1])
        with a:
            seguro(apilado)
        with b:
            cgrid(cmp("Estaciones", "6 + kitting", "3 + 1", "", "Línea más corta · requisito de 6 solo antes", True),
                  cmp("Eficiencia del balanceo", "69.8 %", "98.2 %", "", "Propuesta con C = 452 s", True),
                  cmp("Área de producción", f"{D.LAYOUT['am']}", f"{D.LAYOUT['dm']}", "m²",
                      f"−{100 * (1 - D.LAYOUT['dm'] / D.LAYOUT['am']):.1f} %", True))

    elif sub == OPC_DISENO[3]:
        v = D.VSM_DM
        kgrid(kpi("Takt time", "720", "s", "Jornada 1 h · 5 carritos/día", None, MARINO),
              kpi("Cuello de botella", "E3", "", "481.69 s = 67 % del takt", ("ok", "Cumple takt"), BIEN),
              kpi("Lead time (1 carrito)", f"{v['lead_dias']}", "días", f"TVA {v['tva']:,.2f} s", None, NARANJA_MARCA),
              kpi("25 carritos OK", f"{v['lt25_sem']}", "semanas", f"{v['lt25_dias']} días · antes: 26.9 semanas", ("ok", "−93 %"), BIEN),
              kpi("Sistema", "Pull", "", "Supermercados kanban + carril FIFO", None, AQUA))
        vista = secciones("vsm_dm", ["Actual (con mejoras)", "Actual visual", "Futuro propuesto", "Layout antes vs después"])
        if vista.startswith("Layout"):
            galeria([("c_layout_am.png", "Antes · 4.5291 m²"), ("c_layout_dm.png", "Después · 3.1788 m²")])
        else:
            imagen(RAIZ / "assets" / {"Actual (con mejoras)": "v_vsm_dm.png", "Actual visual": "v_vsm_dm_visual.png",
                                      "Futuro propuesto": "v_vsm_futuro.png"}[vista], vista)

    else:
        def dona():
            fig = go.Figure(go.Pie(labels=[x[0] for x in D.EMPAQUE], values=[x[1] for x in D.EMPAQUE], hole=.62,
                                   marker=dict(colors=[BIEN, NARANJA_MARCA, AMBAR_MARCA, GRIS],
                                               line=dict(color="white", width=2)),
                                   textinfo="percent", hovertemplate="%{label}: %{value} g (%{percent})<extra></extra>",
                                   sort=False))
            fig.add_annotation(text="<b>90.4 %</b><br>cartón", showarrow=False, font=dict(size=20, color=MARINO))
            mostrar(estilo(fig, "Composición del empaque (143.82 g)", 400), "Mejorar", "Empaque")
        a, b = st.columns([1, 1.2])
        with a:
            seguro(dona)
        with b:
            st.image(str(RAIZ / "assets" / "p_empaque.jpg"), caption="Caja exhibidora Smart Motion Vehicle")
        kgrid(kpi("Plástico contaminante", "7.91", "%", "Acetato + PVC = 11.37 g", None, NARANJA_MARCA),
              kpi("Cartón por gramo de plástico", "11.43", "g", "Material reciclable", ("ok", "Sustentable"), BIEN),
              kpi("Dimensiones", "32.5 × 10 × 15.2", "cm", "Caja de cartón microcorrugado", None, MARINO))
