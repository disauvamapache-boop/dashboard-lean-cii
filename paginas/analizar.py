"""FASE 3 · ANALIZAR — de la lluvia de ideas a las X vitales: DCA, correlación, regresión, PCA, Pareto, desperdicios y AMEF."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from paginas import datos_fases as D
from ui import (AMBAR_MARCA, AQUA, BIEN, C_EST, GRIS, MAL, MARINO, NARANJA_MARCA, RAIZ, TINTA2, VINO, chips, estilo,
                galeria, imagen, kgrid, kpi, mini_hero, mostrar, nota, seccion, secciones, seguro, tabla)

OPC = ["Causa raíz", "X vitales (DCA)", "Mapa de calor", "Regresión lineal", "PCA", "Pareto y desperdicios", "AMEF",
       "Diseño óptimo"]
PAL_CTQ = ["#1757ac", "#f47230", "#00b894", "#f2a600", "#5e1210", "#6aabf1", "#8a93a3"]
DIVERGENTE = [[0, "#1757ac"], [0.5, "#f2f2f2"], [1, "#dc3c3d"]]


def render():
    mini_hero("Fase 3 · Analizar", "¿Por qué no cumplíamos?",
              "De 33 causas posibles a las X vitales, con evidencia estadística.")
    SEC = secciones("analizar", OPC)

    if SEC == OPC[0]:
        df = pd.DataFrame(D.LLUVIA, columns=["CTQ", "Variable", "Tipo"])
        kgrid(kpi("Causas propuestas", len(df), "", "Lluvia de ideas + 5 porqués", None, MARINO),
              kpi("CTQ analizados", df["CTQ"].nunique(), "", "Distancia, desviación, tiempo…", None, NARANJA_MARCA),
              kpi("X potenciales", 8, "", "Filtradas con Ishikawa (6M)", None, AMBAR_MARCA),
              kpi("X vitales", 8, "", "Confirmadas con DCA", ("ok", "Al menos 1 Y"), BIEN))

        def sol():
            df["n"] = 1
            fig = go.Figure(go.Sunburst(
                labels=["Causas"] + list(df["CTQ"].unique()) + list(df["Variable"]),
                parents=[""] + ["Causas"] * df["CTQ"].nunique() + list(df["CTQ"]),
                values=[len(df)] + [int((df["CTQ"] == c).sum()) for c in df["CTQ"].unique()] + [1] * len(df),
                branchvalues="total", insidetextorientation="radial",
                marker=dict(colors=[MARINO] + PAL_CTQ[:df["CTQ"].nunique()]
                            + [dict(zip(df["CTQ"].unique(), PAL_CTQ))[c] for c in df["CTQ"]]),
                hovertemplate="<b>%{label}</b><br>%{value} causa(s)<extra></extra>"))
            mostrar(estilo(fig, "Lluvia de ideas por CTQ", 560, "Clic en un CTQ para acercar · clic al centro para volver"),
                    "Analizar", "Lluvia de ideas")

        def por_tipo():
            t = df.groupby("Tipo").size().sort_values()
            fig = go.Figure(go.Bar(x=t.values, y=t.index, orientation="h", marker_color=MARINO, text=t.values,
                                   textposition="outside"))
            fig.update_xaxes(title="Causas")
            mostrar(estilo(fig, "Causas por tipo (6M)", 560), "Analizar", "Causas por tipo")
        a, b = st.columns([1.5, 1])
        with a:
            seguro(sol)
        with b:
            seguro(por_tipo)
        cats = [("Sistema de frenado", "Vueltas, longitud y grosor del hilo, cinta"),
                ("Alineación", "Holgura, tuercas, ruedas, masa"), ("Condiciones de prueba", "Liberación y pista"),
                ("Uniones", "Torque y secuencia de apriete"), ("Flujo de la línea", "E5 cuello de botella, WIP")]
        st.markdown(chips([f"{a_}: {b_}" for a_, b_ in cats], "🔎"), unsafe_allow_html=True)

    elif SEC == OPC[1]:
        def matriz():
            xs = [x[0] for x in D.DCA_X]; ys = ["Y1 Distancia", "Y2 Desviación", "Y3 Tiempo"]
            p = np.array([[x[1], x[2], x[3]] for x in D.DCA_X])
            vit = np.array([[x[4], x[5], x[6]] for x in D.DCA_X])
            txt = [[("✓ " if vit[i, j] else "") + f"p = {p[i, j]:.3f}" for j in range(3)] for i in range(len(xs))]
            fig = go.Figure(go.Heatmap(z=vit, x=ys, y=xs, text=txt, texttemplate="%{text}", textfont=dict(size=14),
                                       colorscale=[[0, "#eef1f6"], [1, MARINO]], showscale=False, xgap=4, ygap=4,
                                       hovertemplate="%{y} → %{x}<br>%{text}<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            mostrar(estilo(fig, "Matriz de X vitales (DCA, α = 0.05)", 520, "Azul = influye significativamente en la Y"),
                    "Analizar", "Matriz X vitales")
        seguro(matriz)
        kgrid(kpi("X vitales de Y1", 4, "", "Vueltas, grosor, longitud, sujeción", None, C_EST["E1"]),
              kpi("X vitales de Y2", 4, "", "Masa, holgura, tuercas, sujeción", None, C_EST["E2"]),
              kpi("X vitales de Y3", 7, "", "Todas excepto la masa", None, C_EST["E3"]),
              kpi("Común a las 3", "X8", "", "Tipo de sujeción del hilo", ("ok", "Prioridad"), BIEN))

    elif SEC == OPC[2]:
        fac = secciones("an_factor", list(D.CORR))
        niv, y1, y2, y3 = D.CORR[fac]

        def heat():
            z = [y1, y2, y3]
            fig = go.Figure(go.Heatmap(z=z, x=niv, y=["Y1 Distancia", "Y2 Desviación", "Y3 Tiempo"], zmin=-1, zmax=1,
                                       colorscale=DIVERGENTE, text=[[f"{v:+.3f}" for v in r] for r in z],
                                       texttemplate="%{text}", textfont=dict(size=16), xgap=3, ygap=3,
                                       colorbar=dict(title="r"), hovertemplate="%{y} · %{x}: r = %{z:.3f}<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            mostrar(estilo(fig, f"Correlación: {fac} vs Y1, Y2, Y3", 380, "Rojo = aumenta la Y · Azul = la disminuye"),
                    "Analizar", f"Mapa {fac}")

        def resumen():
            filas = []
            for f, (nv, a, b, c) in D.CORR.items():
                filas.append([f, max(map(abs, a)), max(map(abs, b)), max(map(abs, c))])
            m = pd.DataFrame(filas, columns=["Factor", "Y1", "Y2", "Y3"]).set_index("Factor")
            fig = go.Figure(go.Heatmap(z=m.values, x=["Y1 Distancia", "Y2 Desviación", "Y3 Tiempo"], y=m.index,
                                       colorscale=[[0, "#f5f7fb"], [1, VINO]], zmin=0, zmax=1, xgap=3, ygap=3,
                                       text=np.round(m.values, 2), texttemplate="%{text}",
                                       hovertemplate="%{y} → %{x}: |r| máx = %{z:.2f}<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            mostrar(estilo(fig, "Fuerza de cada factor", 420, "|r| máximo entre sus niveles"), "Analizar", "Fuerza factores")
        a, b = st.columns([1.3, 1])
        with a:
            seguro(heat)
        with b:
            seguro(resumen)
        st.markdown(chips(["Longitud del hilo: r = −0.79 con Y1 (256 mm)", "417 mm: r = 0.78 con Y3",
                           "Sujeción masking: r = 0.66 con Y2"], "💡"), unsafe_allow_html=True)
        seccion("Mapa de calor con clúster jerárquico · Python")
        galeria([("a_heat_cluster.png", "Correlaciones de las 24 combinaciones X–Y con clúster"),
                 ("a_dendro.png", "Dendrograma de agrupamiento")])

    elif SEC == OPC[3]:
        fac = secciones("an_reg", list(D.MEDIAS))
        x, y1, y2, y3 = D.MEDIAS[fac]

        def reg():
            cols = st.columns(3)
            for c, (nom, y, col) in zip(cols, [("Y1 Distancia (cm)", y1, C_EST["E1"]), ("Y2 Desviación (cm)", y2, C_EST["E2"]),
                                                ("Y3 Tiempo (s)", y3, C_EST["E3"])]):
                b1, b0 = np.polyfit(x, y, 1)
                pred = b0 + b1 * np.array(x)
                r2 = 1 - ((np.array(y) - pred) ** 2).sum() / ((np.array(y) - np.mean(y)) ** 2).sum()
                xx = np.linspace(min(x), max(x), 50)
                fig = go.Figure()
                fig.add_scatter(x=xx, y=b0 + b1 * xx, mode="lines", line=dict(color=col, width=3), name="Recta",
                                hoverinfo="skip")
                fig.add_scatter(x=x, y=y, mode="markers", marker=dict(size=14, color=col, line=dict(color="white", width=2)),
                                name="Media por nivel", hovertemplate="x = %{x}<br>Y = %{y}<extra></extra>")
                fig.update_layout(showlegend=False)
                fig.update_xaxes(title=fac)
                with c:
                    mostrar(estilo(fig, nom, 340, f"ŷ = {b0:.2f} {'+' if b1 >= 0 else '−'} {abs(b1):.3f}·x · R² = {r2:.2f}"),
                            "Analizar", f"Regresión {nom}")
        seguro(reg)
        nota("Recta ajustada sobre las medias por nivel del análisis en Python (3.10); las gráficas completas con cada corrida "
             "están abajo.")
        seccion("Evaluación por factor con regresión · Python")
        galeria([("a_factor_y1.png", "Influencia de cada factor sobre la distancia (Y1)"),
                 ("a_factor_y2.png", "Influencia sobre la desviación lateral (Y2)"),
                 ("a_factor_y3.png", "Influencia sobre el tiempo (Y3)")], cols=1)

    elif SEC == OPC[4]:
        def scree():
            fig = go.Figure()
            fig.add_bar(x=["PC1", "PC2", "PC3"], y=D.PCA_VAR, marker_color=MARINO, name="Varianza",
                        text=[f"{v} %" for v in D.PCA_VAR], textposition="outside")
            fig.add_scatter(x=["PC1", "PC2", "PC3"], y=np.cumsum(D.PCA_VAR), mode="lines+markers", name="Acumulada",
                            line=dict(color=NARANJA_MARCA, width=3), marker=dict(size=10))
            fig.update_yaxes(title="% de varianza", range=[0, 110])
            mostrar(estilo(fig, "2 componentes explican 82.5 %", 380), "Analizar", "Scree")

        def cargas():
            m = pd.DataFrame(D.PCA_CARGAS, index=["PC1", "PC2", "PC3"]).T
            fig = go.Figure(go.Heatmap(z=m.values, x=m.columns, y=m.index, zmin=-1, zmax=1, colorscale=DIVERGENTE,
                                       text=m.values, texttemplate="%{text:.3f}", textfont=dict(size=16), xgap=3, ygap=3))
            fig.update_yaxes(autorange="reversed")
            mostrar(estilo(fig, "Cargas", 380, "PC1 = desempeño global · PC2 = desviación"), "Analizar", "Cargas")
        a, b = st.columns(2)
        with a:
            seguro(scree)
        with b:
            seguro(cargas)
        galeria([("a_pca_biplot.png", "Biplot PCA por factor (puntos = corridas, X = centroide del nivel)")], cols=1)

    elif SEC == OPC[5]:
        def pareto():
            et = [p[0] for p in D.PARETO_AM]; n = [p[1] for p in D.PARETO_AM]; acu = np.cumsum(n) / sum(n) * 100
            fig = go.Figure()
            fig.add_bar(x=et, y=n, marker_color=[VINO if a <= 81 else GRIS for a in acu], name="Retrabajos", text=n,
                        textposition="outside")
            fig.add_scatter(x=et, y=acu, yaxis="y2", mode="lines+markers", name="% acumulado",
                            line=dict(color=NARANJA_MARCA, width=3))
            fig.update_layout(yaxis=dict(title="Retrabajos", range=[0, 16]),
                              yaxis2=dict(overlaying="y", side="right", range=[0, 105], ticksuffix=" %", showgrid=False))
            mostrar(estilo(fig, "2 causas = 74.2 % de los retrabajos", 400, "Pareto de retrabajo · semana 2 (31 en 17 corridas)"),
                    "Analizar", "Pareto AM")

        def desp():
            d = sorted(D.DESPERDICIOS_AM, key=lambda x: x[1])
            fig = go.Figure(go.Bar(x=[x[1] for x in d], y=[x[0] for x in d], orientation="h", marker_color=NARANJA_MARCA,
                                   text=[f"{x[1]} {x[2]}" for x in d], textposition="outside"))
            fig.update_xaxes(range=[0, 22])
            mostrar(estilo(fig, "Desperdicios de calidad y materia prima", 400), "Analizar", "Desperdicios")
        a, b = st.columns([1.2, 1])
        with a:
            seguro(pareto)
        with b:
            seguro(desp)
        kgrid(kpi("Scrap", "94.44", "%", "17 de 18 carritos", ("alerta", "Meta < 5 %"), MAL),
              kpi("Con retrabajo", "88.9", "%", "16 de 18 en inspección", None, VINO),
              kpi("WIP sin salida", "61–67", "%", "E1 a E4 producen de más", None, NARANJA_MARCA),
              kpi("Detección", "E6", "", "Defectos de E5 y kitting se ven al final", None, AMBAR_MARCA))

    elif SEC == OPC[6]:
        tipo = secciones("an_amef", ["Proceso", "Diseño (hilo y rodetes)"])
        datos = D.AMEF_PROCESO if tipo == "Proceso" else D.AMEF_DISENO

        def pesas():
            d = sorted(datos, key=lambda r: r[1])
            fig = go.Figure()
            for et, a, b in d:
                fig.add_scatter(x=[b, a], y=[et, et], mode="lines", line=dict(color="#d0d4dc", width=6), showlegend=False,
                                hoverinfo="skip")
            fig.add_scatter(x=[r[1] for r in d], y=[r[0] for r in d], mode="markers", name="NPR inicial",
                            marker=dict(size=16, color=MAL, line=dict(color="white", width=2)))
            fig.add_scatter(x=[r[2] for r in d], y=[r[0] for r in d], mode="markers", name="NPR después de acciones",
                            marker=dict(size=16, color=BIEN, line=dict(color="white", width=2)))
            fig.update_xaxes(title="NPR (S × O × D)")
            mostrar(estilo(fig, f"AMEF de {tipo.lower()}: el riesgo baja con las acciones", 120 + 48 * len(d)),
                    "Analizar", f"AMEF {tipo}")
        seguro(pesas)
        ini = np.mean([r[1] for r in datos]); fin = np.mean([r[2] for r in datos])
        kgrid(kpi("NPR promedio inicial", f"{ini:.0f}", "", f"{len(datos)} modos de falla", None, MAL),
              kpi("NPR promedio residual", f"{fin:.0f}", "", "Con acciones tomadas", ("ok", f"−{100 * (1 - fin / ini):.0f} %"),
                  BIEN),
              kpi("AMEF de producto", "15", "cadenas", "8 X vitales → Y1, Y2, Y3 (AIAG-VDA)", None, MARINO))

    else:
        kgrid(*[kpi(f, v, "", "", None, c) for (f, v), c in zip(D.OPTIMO, [MARINO, NARANJA_MARCA, AQUA, AMBAR_MARCA, VINO])])

        def deseab():
            fig = go.Figure(go.Bar(x=[d[1] for d in D.DESEAB], y=[d[0] for d in D.DESEAB], orientation="h",
                                   marker_color=[MARINO, BIEN, AMBAR_MARCA, NARANJA_MARCA],
                                   text=[f"{d[1]:.3f}" for d in D.DESEAB], textposition="outside"))
            fig.update_xaxes(range=[0, 1.12], title="Deseabilidad (0–1)")
            fig.update_yaxes(autorange="reversed")
            mostrar(estilo(fig, "Optimizador de respuestas (Minitab)", 320, "Y1 llega al objetivo; Y3 es la que más limita"),
                    "Analizar", "Deseabilidad")
        a, b = st.columns([1, 1.1])
        with a:
            seguro(deseab)
        with b:
            imagen(RAIZ / "assets" / "a_optimizador.png", "Optimización simultánea de respuestas")
        seccion("VSM actual · base del análisis")
        imagen(RAIZ / "assets" / "v_vsm_am.png", "VSM antes de la mejora")
